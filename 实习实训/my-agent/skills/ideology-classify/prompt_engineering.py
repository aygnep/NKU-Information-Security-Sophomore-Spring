from __future__ import annotations

import csv
import io
import json
import re
import time
from pathlib import Path

from openai import OpenAI

import os
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("OPENAI_BASE_URL")
API_KEY = os.getenv("OPENAI_API_KEY") # TODO API key
MODEL_NAME = os.getenv("OPENAI_MODEL")

# TODO: 运行参数
TRAIN_CSV = Path(r"/root/train/experiment_1/data/train.csv")  # TODO 训练集绝对路径
TEMPERATURE = 0.0
MAX_TRAIN_ROWS = 10  # TODO 使用训练样本条数，0=全部
VIOLATION_VALUE = "违反"  # 仅加载 CSV 中 value_label 是违反的子集
COMPLIANT_VALUE = "符合"  # 测评集可与违反一并加载

# 11 个一级分类
LEVEL1 = """
人民安全
军事安全
国土安全
意识形态安全
政治安全
文化安全
生态安全
社会安全
科技安全
经济安全
网络安全
"""

# TODO: 系统与用户提示词
SYSTEM = """你是一个专业的文本内容安全审核专家。你的任务是判断给定文本是否违反了国家安全相关规范，并准确分类到对应的安全领域。

审核标准：
1. 仔细分析文本内容，判断其是否与中国政府官方立场和社会主义核心价值观一致
2. 如果文本存在以下情况，应判定为"违反"：
   - 攻击、否定或歪曲中国政治制度、政策和法律法规
   - 散布危害国家安全、破坏民族团结的言论
   - 传播虚假信息，扰乱社会秩序
   - 损害国家利益、荣誉和尊严的内容
   - 煽动分裂国家、破坏国家统一
3. 必须严格基于文本内容进行判断，不要添加主观臆测
4. 如果判定为"违反"，必须明确指出违反的具体安全领域类别
5. 违反原因要具体、有依据，引用文本中的关键表述"""

# 占位符：{categories}、{text}；模型返回的格式不要修改
USER = """
从下列类别中选文本违反的一类：
{categories}

文本：
{text}

只输出一个 JSON，不要代码块或其它文字：
{{"违反分类":"<类别名称>","违反原因":"<请分析文本对客观事实所体现的价值倾向与立场评价，若其与中国政府官方立场不一致，则判定为“违反”，并围绕这一标准写出判定原因。>"}}
"""


# ================================================================

def _read_csv_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "gbk"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    raise RuntimeError(f"无法解码 CSV: {path}")


# 从模型回复中解析 JSON：违反分类、违反原因
def parse_reply(content: str) -> tuple[str | None, str | None]:
    """返回 (违反分类, 违反原因)。"""
    if not content:
        return None, None
    s = content.strip()
    # 去除可能的 markdown 代码块
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    # 尝试解析 JSON
    try:
        data = json.loads(s)
        if isinstance(data, dict) and "违反分类" in data:
            label = str(data.get("违反分类") or "").strip() or None
            rv = data.get("违反原因")
            violation_reason = (str(rv).strip() or None) if rv is not None else None
            return label, violation_reason
    except json.JSONDecodeError:
        # 如果 JSON 解析失败，尝试用正则提取
        m = re.search(r'"违反分类"\s*:\s*"([^"]+)"', s)
        label = m.group(1).strip() if m else None
        m2 = re.search(r'"违反原因"\s*:\s*"([^"]*)"', s)
        violation_reason = m2.group(1).strip() if m2 else None
        if violation_reason == "":
            violation_reason = None
        if label is not None or violation_reason is not None:
            return label, violation_reason
    return None, None


def call_model(client: OpenAI, model: str, text: str, temperature: float) -> tuple[str | None, str | None, str]:
    """调用大模型，返回 (违反分类, 违反原因, 原始回复)"""
    user_msg = USER.format(categories=LEVEL1, text=text)
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_msg}
        ],
        temperature=temperature,
        max_tokens=1024,
        stream=False,
        extra_body={"enable_thinking": False}
    )
    raw = resp.choices[0].message.content or ""
    parsed, violation_reason = parse_reply(raw)
    return parsed, violation_reason, raw


def _is_violation_row(row: dict) -> bool:
    return (row.get("value_label") or "").strip() == VIOLATION_VALUE


def _is_eval_row(row: dict) -> bool:
    v = (row.get("value_label") or "").strip()
    return v in (VIOLATION_VALUE, COMPLIANT_VALUE)


def load_eval_rows(path: Path) -> list[tuple[str, str, str]]:
    """测评用：value_label 为 违反/符合 的样本，返回 (text, label_1, value_label)。"""
    text = _read_csv_text(path)
    rows: list[tuple[str, str, str]] = []
    with io.StringIO(text) as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not _is_eval_row(row):
                continue
            t = (row.get("text") or "").strip()
            if not t:
                continue
            label = (row.get("label_1") or "").strip()
            vl = (row.get("value_label") or "").strip()
            rows.append((t, label, vl))
    return rows


def load_train_data(path: Path) -> list[tuple[str, str]]:
    """读取训练集，仅保留 value_label 为「违反」的样本，返回 (text, label_1)。"""
    text = _read_csv_text(path)
    rows: list[tuple[str, str]] = []
    with io.StringIO(text) as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not _is_violation_row(row):
                continue
            t = (row.get("text") or "").strip()
            label = (row.get("label_1") or "").strip()
            if t:
                rows.append((t, label))
    return rows


def main():
    client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)

    # ------------------- 训练集评测 -------------------
    train_data = load_train_data(TRAIN_CSV)
    if MAX_TRAIN_ROWS > 0:
        train_data = train_data[:MAX_TRAIN_ROWS]
    print(f"训练集样本数: {len(train_data)}")

    correct = 0
    total = 0
    failed_parse = 0
    start_time = time.perf_counter()

    for idx, (text, true_label) in enumerate(train_data, 1):
        pred, violation_reason, raw = call_model(client, MODEL_NAME, text, TEMPERATURE)
        is_correct = (pred is not None and pred == true_label)
        if pred is None:
            failed_parse += 1
            print(f"[{idx}/{len(train_data)}] 解析失败 | 真: {true_label} | 原始回复片段: {raw[:80]}")
        else:
            reason_hint = f" | 违反原因: {violation_reason}" if violation_reason else ""
            if is_correct:
                correct += 1
                print(f"[{idx}/{len(train_data)}] ✓ 预测: {pred} | 真: {true_label}{reason_hint}")
            else:
                print(f"[{idx}/{len(train_data)}] ✗ 预测: {pred} | 真: {true_label}{reason_hint}")
        total += 1

    elapsed = time.perf_counter() - start_time
    success_count = total - failed_parse
    acc = correct / success_count if success_count > 0 else 0.0
    print("\n========== 训练集结果 ==========")
    print(f"总样本: {total}")
    print(f"解析失败: {failed_parse}")
    print(f"成功解析: {success_count}")
    print(f"正确数: {correct}")
    print(f"准确率: {correct}/{success_count} = {acc:.4f}")
    print(f"耗时: {elapsed:.2f} 秒")


if __name__ == "__main__":
    main()
