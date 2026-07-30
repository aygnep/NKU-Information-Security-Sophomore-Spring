#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""单条文本 LLM 分类脚本"""
import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("OPENAI_BASE_URL")
API_KEY = os.getenv("OPENAI_API_KEY")
MODEL_NAME = os.getenv("OPENAI_MODEL")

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

USER = """
从下列类别中选文本违反的一类：
{categories}

文本：
{text}

只输出一个 JSON，不要代码块或其它文字：
{{"违反分类":"<类别名称>","违反原因":"<请分析文本对客观事实所体现的价值倾向与立场评价，若其与中国政府官方立场不一致，则判定为"违反"，并围绕这一标准写出判定原因。>"}}
"""

def call_model(text: str) -> dict:
    client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)
    user_msg = USER.format(categories=LEVEL1, text=text)
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_msg}
        ],
        temperature=0.0,
        max_tokens=1024,
        stream=False,
        extra_body={"enable_thinking": False}
    )
    raw = resp.choices[0].message.content or ""
    
    # 解析 JSON
    import re
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    
    try:
        data = json.loads(s)
        return data
    except:
        return {"raw": raw}

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="待分类文本")
    args = parser.parse_args()
    
    result = call_model(args.text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
