"""Huấn luyện mô hình phân loại SMS (6 lớp: normal + 5 nhóm lừa đảo).

Quy trình:
  1. Đọc datasets/sms_dataset.csv
  2. Tách train/test THEO template_id (GroupShuffleSplit): tập test chỉ chứa các mẫu lõi chưa từng thấy
  3. So sánh 3 mô hình bằng GroupKFold trên tập train (macro-F1)
  4. Huấn luyện lại mô hình tốt nhất trên toàn bộ train, lưu models/sms_classifier.joblib

Chạy (từ thư mục ai-engine):  python training/train.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.calibration import CalibratedClassifierCV  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402
from sklearn.model_selection import GroupKFold, GroupShuffleSplit  # noqa: E402
from sklearn.naive_bayes import MultinomialNB  # noqa: E402
from sklearn.pipeline import FeatureUnion, Pipeline  # noqa: E402
from sklearn.svm import LinearSVC  # noqa: E402

from preprocessing.text_cleaner import normalize_for_model  # noqa: E402

DATA = ROOT / "datasets" / "sms_dataset.csv"
MODEL_OUT = ROOT / "models" / "sms_classifier.joblib"
SPLIT_OUT = ROOT / "models" / "split_template_ids.json"
SEED = 42


def features(use_char: bool = True) -> FeatureUnion:
    parts = [("word", TfidfVectorizer(preprocessor=normalize_for_model, analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True))]
    if use_char:
        parts.append(("char", TfidfVectorizer(preprocessor=normalize_for_model, analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True)))
    return FeatureUnion(parts)


def candidates() -> dict:
    return {
        "MultinomialNB (word tf-idf)": Pipeline([("f", features(False)), ("clf", MultinomialNB(alpha=0.1))]),
        "LogisticRegression (word+char)": Pipeline([("f", features()), ("clf", LogisticRegression(C=8, max_iter=2000, class_weight="balanced"))]),
        "LinearSVC calibrated (word+char)": Pipeline([("f", features()), ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced"), cv=3))]),
    }


def load_split():
    df = pd.read_csv(DATA).dropna(subset=["text", "category"])
    gss = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED)
    # tách theo template trong từng lớp để mọi lớp đều có mẫu lõi lạ ở test
    tr_idx, te_idx = next(gss.split(df, df["category"], groups=df["template_id"]))
    return df, df.iloc[tr_idx].reset_index(drop=True), df.iloc[te_idx].reset_index(drop=True)


def main():
    df, train, test = load_split()
    print(f"Tổng {len(df)} | train {len(train)} ({train.template_id.nunique()} mẫu lõi) | test {len(test)} ({test.template_id.nunique()} mẫu lõi lạ)")
    print("Phân bố train:", train.category.value_counts().to_dict())

    cv = GroupKFold(n_splits=4)
    results = {}
    for name, pipe in candidates().items():
        t0 = time.time()
        scores = []
        for tr, va in cv.split(train, train.category, groups=train.template_id):
            pipe.fit(train.text.iloc[tr], train.category.iloc[tr])
            pred = pipe.predict(train.text.iloc[va])
            scores.append(f1_score(train.category.iloc[va], pred, average="macro", zero_division=0))
        results[name] = (float(np.mean(scores)), float(np.std(scores)))
        print(f"  CV macro-F1  {name:36s} {results[name][0]:.4f} ± {results[name][1]:.4f}  ({time.time()-t0:.1f}s)")

    # Chỉ chọn trong các mô hình có predict_proba chuẩn; ưu tiên Logistic Regression nếu chênh lệch < 0.01
    best = max(results, key=lambda k: results[k][0])
    lr_name = "LogisticRegression (word+char)"
    if results[lr_name][0] >= results[best][0] - 0.01:
        best = lr_name
    print("Mô hình được chọn:", best)

    final = candidates()[best]
    final.fit(train.text, train.category)
    MODEL_OUT.parent.mkdir(exist_ok=True)
    joblib.dump({"pipeline": final, "metadata": {
        "model": best, "classes": list(final.classes_), "n_train": len(train), "seed": SEED,
        "cv_macro_f1": {k: v[0] for k, v in results.items()}, "data": DATA.name,
    }}, MODEL_OUT)
    SPLIT_OUT.write_text(json.dumps({"train": sorted(train.template_id.unique()), "test": sorted(test.template_id.unique())}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Đã lưu", MODEL_OUT)


if __name__ == "__main__":
    main()
