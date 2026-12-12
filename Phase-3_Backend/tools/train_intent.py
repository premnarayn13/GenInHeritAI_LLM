"""Train TF-IDF + Multinomial Logistic Regression intent classifier and export pure-JSON weights (no pickle)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

from tools.gen_intent_data import build_intent_dataset


def train_and_export(out_path: Path = Path("app/orchestrator/intent_weights.json")) -> float:
    samples = build_intent_dataset(per_intent=220, seed=42)
    texts = [s[0] for s in samples]
    labels = [s[1] for s in samples]

    x_train, x_test, y_train, y_test = train_test_split(texts, labels, test_size=0.20, random_state=42, stratify=labels)

    vec = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True,
        max_features=4000,
        token_pattern=r"(?u)\b[a-z0-9_.:>-]+\b",
    )
    x_tr_mat = vec.fit_transform(x_train)
    x_te_mat = vec.transform(x_test)

    clf = LogisticRegression(C=6.0, max_iter=1000, random_state=42)
    clf.fit(x_tr_mat, y_train)

    preds = clf.predict(x_te_mat)
    macro_f1 = float(f1_score(y_test, preds, average="macro"))
    print(f"Held-out macro-F1: {macro_f1:.4f} (samples={len(samples)}, train={len(x_train)}, test={len(x_test)})")
    if macro_f1 < 0.95:
        raise RuntimeError(f"Macro-F1 {macro_f1:.4f} is below required 0.95 gate")

    vocab = {str(k): int(v) for k, v in vec.vocabulary_.items()}
    idf = [float(x) for x in vec.idf_.tolist()]
    payload = {
        "schema_version": 1,
        "macro_f1": round(macro_f1, 6),
        "classes": [str(c) for c in clf.classes_.tolist()],
        "vocab": vocab,
        "idf": idf,
        "coef": [[float(v) for v in row] for row in clf.coef_.tolist()],
        "intercept": [float(v) for v in clf.intercept_.tolist()],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    print(f"Exported JSON weights to {out_path} ({out_path.stat().st_size} bytes)")
    return macro_f1


if __name__ == "__main__":
    # Run from backend root so `tools` resolves cleanly
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    train_and_export()
