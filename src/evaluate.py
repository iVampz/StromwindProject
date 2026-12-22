"""python -m src.evaluate --arch resnet50  -> รายงาน precision/recall + confusion matrix บน test set"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow import keras

from . import config as C
from .dataset import TyphoonSequence


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default="resnet50")
    ap.add_argument("--batch", type=int, default=32)
    a = ap.parse_args()

    test = pd.read_csv(C.WORK / "split_test.csv", dtype={"storm_id": str})
    model = keras.models.load_model(C.MODELS / f"{a.arch}.keras")
    seq = TyphoonSequence(test, a.arch, a.batch, shuffle=False)
    pred = model.predict(seq).argmax(1)
    y = test.label.to_numpy()

    labels = list(range(len(C.CLASS_NAMES)))
    rep = classification_report(y, pred, labels=labels, target_names=C.CLASS_NAMES, zero_division=0)
    print(rep)
    (C.WORK / f"{a.arch}_report.txt").write_text(rep)

    cm = confusion_matrix(y, pred, labels=labels)
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(labels, C.CLASS_NAMES); ax.set_yticks(labels, C.CLASS_NAMES)
    ax.set_xlabel("Predicted"); ax.set_ylabel("True")
    for i in labels:
        for j in labels:
            ax.text(j, i, cm[i, j], ha="center", va="center")
    fig.tight_layout(); fig.savefig(C.WORK / f"{a.arch}_confusion.png", dpi=120)
    print("saved report + confusion matrix in", C.WORK)


if __name__ == "__main__":
    main()
