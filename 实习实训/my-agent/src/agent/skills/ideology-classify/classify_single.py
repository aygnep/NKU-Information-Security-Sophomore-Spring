#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""单条文本快速分类脚本"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bert import predict_text

BASE_DIR = Path(__file__).resolve().parent
BERT_MODEL_DIR = BASE_DIR / "trained_bert"

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="待分类文本")
    args = parser.parse_args()
    
    result = predict_text(args.text, model_dir=str(BERT_MODEL_DIR.resolve()), max_len=128)
    print(result.get("label", "未知"))
