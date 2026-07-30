import time
import argparse
import json
from pathlib import Path

import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, f1_score, classification_report


class TextDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_len):
        self.encodings = tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=max_len,
            return_tensors="pt"
        )
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: v[idx] for k, v in self.encodings.items()}
        item["labels"] = self.labels[idx]
        return item


def read_csv(path, text_col, label_col, samples=None):
    df = pd.read_csv(path)
    df = df.dropna(subset=[text_col, label_col])
    df = df[[text_col, label_col]].copy()
    df[text_col] = df[text_col].astype(str)
    df[label_col] = df[label_col].astype(str)

    if samples and len(df) > samples:
        df = df.sample(n=samples, random_state=42)

    return df

def load_text_classifier(model_dir: str | Path, max_len: int = 128) -> dict:
    """从磁盘加载 tokenizer 与模型各一次，供多次 predict_text(..., classifier=...) 复用。"""
    model_path = str(Path(model_dir).resolve())
    device = torch.device("cpu")
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path).to(device)
    model.eval()
    return {"tokenizer": tokenizer, "model": model, "device": device, "max_len": max_len}


def predict_text(text, model_dir="./trained_bert", max_len=128, classifier=None):
    """
    使用保存好的 rbt3/BERT 模型预测单条文本

    参数:
        text: 输入文本
        model_dir: 保存好的模型目录（未传 classifier 时使用）
        max_len: tokenizer 最大长度（未传 classifier 时使用）
        classifier: 由 load_text_classifier 返回的对象；传入则不再重复加载权重

    返回:
        {
            "label": 预测标签,
            "confidence": 置信度,
            "probabilities": 各标签概率
        }
    """
    if classifier is None:
        classifier = load_text_classifier(model_dir, max_len)

    tokenizer = classifier["tokenizer"]
    model = classifier["model"]
    device = classifier["device"]
    use_max_len = classifier["max_len"]

    # tokenize
    inputs = tokenizer(
        text,
        truncation=True,
        padding=True,
        max_length=use_max_len,
        return_tensors="pt"
    )

    inputs = {k: v.to(device) for k, v in inputs.items()}

    # 推理
    with torch.no_grad():
        outputs = model(**inputs)

        probs = torch.softmax(outputs.logits, dim=-1)[0]

        pred_id = torch.argmax(probs).item()

    # 标签映射
    label = model.config.id2label[pred_id]

    return {
        "label": label
    }


# =========================================================
# TODO 1：完成训练函数
# =========================================================
def train_epoch(model, train_loader, optimizer, device, epochs):
    model.train()

    total_steps = 0

    for epoch in range(epochs):
        epoch_loss = 0
        step_count = 0

        for batch in train_loader:
            # TODO 1.1 将 batch 中的 tensor 放到 device 上
            batch = {k: v.to(device) for k, v in batch.items()}

            # TODO 1.2 梯度清零
            optimizer.zero_grad()

            # TODO 1.3 前向传播，得到 outputs
            outputs = model(**batch)

            # TODO 1.4 获取 loss
            loss = outputs.loss

            # TODO 1.5 反向传播
            loss.backward()

            # TODO 1.6 更新参数
            optimizer.step()

            # TODO 1.7 累加 loss 和 step 数
            epoch_loss += loss.item()
            step_count += 1

        avg_loss = epoch_loss / step_count

        print(
            f"Epoch {epoch + 1}/{epochs} "
            f"| loss={avg_loss:.4f}"
        )

        final_avg_loss = epoch_loss / step_count
        total_steps += step_count

    return final_avg_loss, total_steps


def evaluate(model, test_loader, device):
    preds = []
    true_labels = []

    model.eval()

    with torch.no_grad():
        for batch in test_loader:
            labels_batch = batch["labels"].tolist()

            # 评估时 labels 不需要输入模型，只输入 input_ids、attention_mask 等
            inputs = {
                k: v.to(device)
                for k, v in batch.items()
                if k != "labels"
            }

            outputs = model(**inputs)
            pred = torch.argmax(outputs.logits, dim=-1).cpu().tolist()

            preds.extend(pred)
            true_labels.extend(labels_batch)

    return true_labels, preds


def main():
    parser = argparse.ArgumentParser()
    # TODO 2：修改参数
    parser.add_argument("--train", default=Path("/root/train/experiment_1/data/train.csv"), help="训练集/root/train/experiment_1/data/train.csv")
    parser.add_argument("--test", default=Path("/root/train/experiment_1/data/test.csv"), help="/root/train/experiment_1/data/test.csv")
    parser.add_argument("--text_col", default="text")
    parser.add_argument("--label_col", default="value_label")
    parser.add_argument("--model", default="./models/rbt3")
    parser.add_argument("--samples", type=int, default=None)
    parser.add_argument("--test_samples", type=int, default=None)
    parser.add_argument("--max_len", type=int, default=64, help="文本最大长度，超过会被截断")
    parser.add_argument("--batch_size", type=int, default=10, help="每次送入模型训练的数据数量")
    parser.add_argument("--epochs", type=int, default=3, help="模型完整训练数据集的轮数")
    parser.add_argument("--lr", type=float, default=5e-5, help="学习率，控制模型参数更新速度")
    parser.add_argument("--output_dir", default="./trained_bert")
    args = parser.parse_args()

    device = torch.device("cpu")
    print(f"当前设备: {device}")
    print(f"使用模型: {args.model}")

    # 1. 读取数据
    train_df = read_csv(args.train, args.text_col, args.label_col, args.samples)
    test_df = read_csv(args.test, args.text_col, args.label_col, args.test_samples)

    # 2. 构建标签映射
    labels = sorted(train_df[args.label_col].unique())
    label2id = {label: i for i, label in enumerate(labels)}
    id2label = {i: label for label, i in label2id.items()}

    train_df["label_id"] = train_df[args.label_col].map(label2id)
    test_df["label_id"] = test_df[args.label_col].map(label2id)

    test_df = test_df.dropna(subset=["label_id"])
    test_df["label_id"] = test_df["label_id"].astype(int)

    print(f"训练样本数: {len(train_df)}")
    print(f"测试样本数: {len(test_df)}")
    print(f"标签数量: {len(labels)}")
    print(f"标签列表: {labels}")

    # 3. 加载 tokenizer
    tokenizer = AutoTokenizer.from_pretrained(args.model)

    # 4. 构建 Dataset 和 DataLoader
    train_dataset = TextDataset(
        train_df[args.text_col].tolist(),
        train_df["label_id"].tolist(),
        tokenizer,
        args.max_len
    )

    test_dataset = TextDataset(
        test_df[args.text_col].tolist(),
        test_df["label_id"].tolist(),
        tokenizer,
        args.max_len
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=args.batch_size,
        shuffle=False
    )

    # 5. 加载分类模型
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model,
        num_labels=len(labels),
        id2label=id2label,
        label2id=label2id
    ).to(device)

    optimizer = AdamW(model.parameters(), lr=args.lr)

    # 6. 训练
    print("\n========== 开始训练 ==========")

    train_start = time.time()

    avg_loss, total_steps = train_epoch(
        model=model,
        train_loader=train_loader,
        optimizer=optimizer,
        device=device,
        epochs=args.epochs
    )

    train_time = time.time() - train_start

    print("\n========== 训练速度 ==========")
    print(f"训练耗时: {train_time:.2f} 秒")
    print(f"训练 step 数: {total_steps}")
    print(f"平均每 step 耗时: {train_time / total_steps:.2f} 秒")
    print(f"训练速度: {len(train_df) * args.epochs / train_time:.2f} 条/秒")

    # 7. 评估
    print("\n========== 开始评估 ==========")

    infer_start = time.time()

    true_labels, preds = evaluate(
        model=model,
        test_loader=test_loader,
        device=device
    )

    infer_time = time.time() - infer_start

    print("\n========== 推理速度 ==========")
    print(f"推理耗时: {infer_time:.2f} 秒")
    print(f"推理速度: {len(test_df) / infer_time:.2f} 条/秒")

    print("\n========== 简要效果 ==========")
    print(f"Accuracy: {accuracy_score(true_labels, preds):.4f}")
    print(f"Macro-F1: {f1_score(true_labels, preds, average='macro'):.4f}")

    print("\n========== 分类报告 ==========")
    print(classification_report(
        true_labels,
        preds,
        target_names=[id2label[i] for i in range(len(labels))],
        digits=4
    ))

    # 8. 保存
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)

    with open(output_dir / "label_map.json", "w", encoding="utf-8") as f:
        json.dump({
            "labels": labels,
            "label2id": label2id,
            "id2label": id2label
        }, f, ensure_ascii=False, indent=2)

    with open(output_dir / "training_args.json", "w", encoding="utf-8") as f:
        json.dump(vars(args), f, default=str, ensure_ascii=False, indent=2)

    print("\n========== 模型保存 ==========")
    print(f"模型、Tokenizer、标签映射和训练参数已保存到: {output_dir.resolve()}")


if __name__ == "__main__":
    main()