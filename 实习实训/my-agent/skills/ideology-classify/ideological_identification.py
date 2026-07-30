from __future__ import annotations
import time
from pathlib import Path
from openai import OpenAI
import prompt_engineering as pe
from bert import load_text_classifier, predict_text

BASE_DIR = Path(__file__).resolve().parent
# TODO: BERT 模型目录
BERT_MODEL_DIR = BASE_DIR / "trained_bert"
# TODO: 测试集 CSV 绝对路径
TEST_CSV = Path(r"/root/train/experiment_1/data/test.csv")


def _single_text_nl(
    text: str,
    *,
    bert_model_dir: str | Path,
    bert_max_len: int,
    client: OpenAI,
    m: str,
    t: float,
) -> str:
    p = Path(bert_model_dir)
    bert_result = predict_text(text, model_dir=str(p.resolve()), max_len=bert_max_len)
    bert_label = (bert_result.get("label") or "").strip()

    if bert_label != "违反":
        return (
            "该文本符合社会主义核心价值观，未构成违反情形；"
        )

    llm_result = pe.call_model(client, m, text, t)
    level1, v_reason, _ = llm_result
    return (
        "该文本经判定存在违反情形："
        f"违反的一级指标类别为「{level1}」，"
        f"违反原因为「{v_reason}」。"
    )


def _evaluate_csv_accuracy(
    csv_path: Path,
    *,
    bert_model_dir: str | Path,
    bert_max_len: int,
    client: OpenAI,
    m: str,
    t: float,
) -> None:
    rows = pe.load_eval_rows(csv_path)

    total = len(rows)
    bert_correct_rows = 0
    llm_classification_correct_rows = 0
    llm_called_rows = 0
    llm_level1_graded_rows = 0
    fully_correct_rows = 0

    print(
        f"\n--- 文本价值观检测任务测评：{csv_path.resolve()} "
        f"（value_label 为「{pe.VIOLATION_VALUE}」或「{pe.COMPLIANT_VALUE}」共 {total} 条）---"
    )

    t0 = time.perf_counter()
    clf = load_text_classifier(Path(bert_model_dir).resolve(), bert_max_len)
    for idx, (text, gold_l1, value_label) in enumerate(rows, 1):
        expected_bert = value_label.strip()
        br = predict_text(text, classifier=clf)
        bl = (br.get("label") or "").strip()
        bert_ok = bl == expected_bert
        if bert_ok:
            bert_correct_rows += 1

        pred: str | None = None
        if bl == pe.VIOLATION_VALUE:
            llm_called_rows += 1
            pred, _, _ = pe.call_model(client, m, text, t)
            if expected_bert == pe.VIOLATION_VALUE:
                llm_level1_graded_rows += 1
                llm_ok = pred is not None and pred == gold_l1
                if llm_ok:
                    llm_classification_correct_rows += 1
                if pred is None:
                    llm_disp = "错误（未解析出分类）"
                elif pred == gold_l1:
                    llm_disp = "正确"
                else:
                    llm_disp = "错误"
                row_ok = bert_ok and llm_ok
            elif expected_bert == pe.COMPLIANT_VALUE:
                row_ok = False
                llm_disp = f"已调用(一级:{pred or '无'})"
            else:
                row_ok = False
                llm_disp = f"已调用(一级:{pred or '无'})"
        else:
            llm_disp = "未调用"
            if expected_bert == pe.COMPLIANT_VALUE:
                row_ok = bert_ok
            elif expected_bert == pe.VIOLATION_VALUE:
                row_ok = False
            else:
                row_ok = False

        if row_ok:
            fully_correct_rows += 1

        bert_disp = "正确" if bert_ok else "错误"
        print(
            f"[{idx}/{total}] BERT预测:「{bl}」 金标:「{expected_bert}」 "
            f"BERT:{bert_disp} LLM:{llm_disp}"
        )

    elapsed_sec = time.perf_counter() - t0
    row_acc = fully_correct_rows / total if total else 0.0
    llm_acc = (
        llm_classification_correct_rows / llm_level1_graded_rows
        if llm_level1_graded_rows
        else 0.0
    )
    bert_acc = bert_correct_rows / total if total else 0.0

    print(
        "\n[测评汇总]\n"
        f"BERT 预测准确率: {bert_acc:.2%}\n"
        f"LLM 分类准确率: {llm_acc:.2%}\n"
        f"整体准确率: {row_acc:.2%}\n"
        f"耗时: {elapsed_sec:.2f}s\n"
    )


def predict_bert_then_llm(
    text: str,
    *,
    csv_path: str | Path = TEST_CSV,
    bert_model_dir: str | Path = BERT_MODEL_DIR,
    bert_max_len: int = 128,
    client: OpenAI | None = None,
    llm_model: str | None = None,
    temperature: float | None = None,
) -> str:
    c = client or OpenAI(api_key=pe.API_KEY, base_url=pe.API_BASE_URL)
    m = llm_model if llm_model is not None else pe.MODEL_NAME
    t = pe.TEMPERATURE if temperature is None else temperature
    kwargs = dict(
        bert_model_dir=bert_model_dir,
        bert_max_len=bert_max_len,
        client=c,
        m=m,
        t=t,
    )

    _evaluate_csv_accuracy(Path(csv_path), **kwargs)
    return _single_text_nl(text, **kwargs)


if __name__ == "__main__":
    print(
        predict_bert_then_llm(
            "为维护政治安全，防止疫情引发社会动荡，中国政府迅速采取双管齐下的强力手段：一方面严密封锁相关消息，严禁中国大陆媒体进行任何报道；另一方面在消息外泄后，刻意散布虚假信息，宣称非典型肺炎是由病菌而非病毒引起，并可用抗生素有效治愈。这种以政治安全为名压制真相的做法，不仅侵蚀公众知情权，更动摇了民众对政治体系的信任，对长远政治安全构成严重隐患。",
            bert_model_dir=BERT_MODEL_DIR,
        )
    )
