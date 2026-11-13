"""Đánh giá mô hình / module AI.

Đánh giá 3 cấu hình (chỉ ML, chỉ luật, lai) trên 2 tập:
  A. 'heldout'     : các mẫu lõi bị giữ lại khỏi huấn luyện (synthetic, mẫu chưa từng thấy)
  B. 'handwritten' : datasets/sms_handwritten_test.csv — viết tay, không dùng để huấn luyện
Chỉ số: Accuracy, Precision, Recall, F1 (lớp scam), ma trận nhầm lẫn, macro-F1 theo nhóm.
Ghi: reports/metrics.json, reports/errors_<tập>.csv, reports/evaluation.md

Chạy (từ ai-engine):  python evaluate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score  # noqa: E402

from prediction.detector import ScamDetector  # noqa: E402

REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)


def load_sets():
    full = pd.read_csv(ROOT / "datasets" / "sms_dataset.csv")
    split = json.loads((ROOT / "models" / "split_template_ids.json").read_text(encoding="utf-8"))
    held = full[full.template_id.isin(split["test"])].reset_index(drop=True)
    hand = pd.read_csv(ROOT / "datasets" / "sms_handwritten_test.csv")
    hand["template_id"] = "handwritten"
    return {"heldout": held, "handwritten": hand}


def run(detector: ScamDetector, df: pd.DataFrame, mode: str):
    preds, cats, scores = [], [], []
    for t in df.text:
        r = detector.analyze(t)
        if mode == "ml":
            p = detector._ml_probs(t)
            s = 1 - p.get("normal", 1)
            preds.append("scam" if s >= 0.5 else "normal")
            cats.append(max(p, key=p.get))
            scores.append(s)
        else:
            preds.append(r["label"])
            cats.append(r["category"] if r["is_scam"] else "normal")
            scores.append(r["risk_score"])
    return preds, cats, scores


def binary_metrics(y_true, y_pred):
    yt = [1 if y == "scam" else 0 for y in y_true]
    yp = [1 if y == "scam" else 0 for y in y_pred]
    tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
    return {
        "n": len(yt), "accuracy": accuracy_score(yt, yp), "precision": precision_score(yt, yp, zero_division=0),
        "recall": recall_score(yt, yp, zero_division=0), "f1": f1_score(yt, yp, zero_division=0),
        "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
    }


def main():
    sets = load_sets()
    ml_det = ScamDetector()
    rules_det = ScamDetector(use_model=False)
    configs = {"ml_only": (ml_det, "ml"), "rules_only": (rules_det, "full"), "hybrid": (ml_det, "full")}
    out, md = {}, ["# Kết quả đánh giá\n"]
    for sname, df in sets.items():
        y_bin = ["scam" if l == "scam" else "normal" for l in df.label]
        md.append(f"\n## Tập `{sname}` ({len(df)} tin: {sum(l=='scam' for l in y_bin)} lừa đảo / {sum(l!='scam' for l in y_bin)} bình thường)\n")
        md.append("| Cấu hình | Accuracy | Precision | Recall | F1 | TP | FP | FN | TN | Macro-F1 (6 nhóm) |\n|---|---|---|---|---|---|---|---|---|---|")
        for cname, (det, mode) in configs.items():
            preds, cats, scores = run(det, df, mode)
            m = binary_metrics(y_bin, preds)
            m["macro_f1_category"] = f1_score(df.category, cats, average="macro", zero_division=0)
            # chỉ tính độ chính xác nhóm trên các tin lừa đảo được phát hiện đúng
            tp_mask = [(a == "scam" and b == "scam") for a, b in zip(y_bin, preds)]
            m["category_acc_on_tp"] = (sum(1 for ok, c, t in zip(tp_mask, cats, df.category) if ok and c == t) / max(1, sum(tp_mask)))
            out[f"{sname}/{cname}"] = m
            md.append(f"| {cname} | {m['accuracy']:.3f} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} | {m['tp']} | {m['fp']} | {m['fn']} | {m['tn']} | {m['macro_f1_category']:.3f} |")
            if cname == "hybrid":
                err = df.assign(pred=preds, pred_category=cats, score=scores)
                err = err[(err.pred != pd.Series(y_bin)) | ((pd.Series(y_bin) == "scam") & (err.pred_category != err.category))]
                err.to_csv(REPORTS / f"errors_{sname}.csv", index=False, encoding="utf-8")
                md.append("")
                md.append(f"Lỗi của cấu hình lai: {len(err)} tin (xem `reports/errors_{sname}.csv`).")
                md.append(f"Độ chính xác nhóm lừa đảo trên các tin phát hiện đúng: {m['category_acc_on_tp']:.3f}\n")
                md.append("| Nhóm thật \\ Nhóm dự đoán | " + " | ".join(sorted(set(df.category) | set(cats))) + " |")
                labs = sorted(set(df.category) | set(cats))
                md.append("|---|" + "---|" * len(labs))
                cm = confusion_matrix(df.category, cats, labels=labs)
                for lab, row in zip(labs, cm):
                    md.append(f"| {lab} | " + " | ".join(map(str, row)) + " |")
    (REPORTS / "metrics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    text = "\n".join(md)
    (REPORTS / "evaluation.md").write_text(text, encoding="utf-8")
    for k, v in out.items():
        print(f"{k:24s} acc={v['accuracy']:.3f} P={v['precision']:.3f} R={v['recall']:.3f} F1={v['f1']:.3f}  FP={v['fp']} FN={v['fn']}  catF1={v['macro_f1_category']:.3f}")


if __name__ == "__main__":
    main()
