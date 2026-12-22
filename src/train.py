"""python -m src.train --arch resnet50   (หรือ densenet121)"""
import argparse
import json

import numpy as np
from sklearn.utils.class_weight import compute_class_weight
from tensorflow import keras

from . import config as C
from .dataset import TyphoonSequence
from .manifest import load_or_build
from .model import build_model, compile_model, set_fine_tune


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default="resnet50", choices=["resnet50", "densenet121"])
    ap.add_argument("--epochs-head", type=int, default=5)
    ap.add_argument("--epochs-ft", type=int, default=15)
    ap.add_argument("--unfreeze", type=int, default=30, help="จำนวนชั้นท้ายของ backbone ที่ปลดล็อกตอน fine-tune")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--weights", default="imagenet", help="imagenet | none")
    ap.add_argument("--limit-storms", type=int, default=None, help="ใช้แค่ N พายุ (ไว้ทดลองเร็ว ๆ)")
    ap.add_argument("--stride", type=int, default=1, help="เลือกทุก ๆ N ภาพต่อพายุ (เช่น 3 = ใช้ 1 ใน 3)")
    ap.add_argument("--mp", action="store_true", help="โหลดข้อมูลแบบ multiprocessing (เร็วขึ้นบน Linux/Kaggle)")
    ap.add_argument("--rebuild", action="store_true", help="สร้าง manifest ใหม่")
    a = ap.parse_args()

    keras.utils.set_random_seed(C.SEED)
    C.MODELS.mkdir(exist_ok=True)
    train, val, test = load_or_build(a.limit_storms, a.rebuild, a.stride)
    print(f"images train/val/test = {len(train)}/{len(val)}/{len(test)}")

    classes = np.unique(train.label)
    cw = dict(zip(classes.tolist(),
                  compute_class_weight("balanced", classes=classes, y=train.label)))
    print("class weights:", cw)

    seq = lambda df, **k: TyphoonSequence(df, a.arch, a.batch, workers=a.workers, use_multiprocessing=a.mp, **k)
    tr, va = seq(train, shuffle=True, augment=True), seq(val, shuffle=False)

    model = build_model(a.arch, weights=a.weights)
    stop = lambda: keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)
    ckpt = lambda: keras.callbacks.ModelCheckpoint(str(C.MODELS / f"{a.arch}_ckpt.keras"), monitor="val_loss", save_best_only=True)
    log = lambda n: keras.callbacks.CSVLogger(str(C.WORK / f"{a.arch}_{n}.csv"))

    # เฟส 1: เทรนเฉพาะหัวจำแนก (backbone แช่แข็ง)
    compile_model(model, 1e-3)
    h1 = model.fit(tr, validation_data=va, epochs=a.epochs_head, class_weight=cw, callbacks=[stop(), ckpt(), log("head")])

    # เฟส 2: fine-tune ชั้นท้ายด้วย learning rate ต่ำ
    set_fine_tune(model, a.unfreeze)
    compile_model(model, 1e-5)
    h2 = model.fit(tr, validation_data=va, epochs=a.epochs_ft, class_weight=cw, callbacks=[stop(), ckpt(), log("finetune")])

    model.save(C.MODELS / f"{a.arch}.keras")
    meta = {"arch": a.arch, "class_names": C.CLASS_NAMES, "img_size": C.IMG_SIZE,
            "val_accuracy_head": h1.history["val_accuracy"][-1],
            "val_accuracy_finetune": h2.history["val_accuracy"][-1]}
    (C.MODELS / f"{a.arch}_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print("saved ->", C.MODELS / f"{a.arch}.keras")


if __name__ == "__main__":
    main()
