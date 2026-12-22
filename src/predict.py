"""ชั้นกลางที่ 'เว็บ' เรียกใช้ — โหลดโมเดล + ทำนาย 1 ภาพ (ไม่มีโค้ด UI อยู่ที่นี่)"""
import json

import numpy as np
from tensorflow import keras

from . import config as C
from .model import preprocess_for


def available_models():
    return sorted(p.stem for p in C.MODELS.glob("*.keras"))


def load_bundle(arch):
    model = keras.models.load_model(C.MODELS / f"{arch}.keras")
    meta = json.loads((C.MODELS / f"{arch}_meta.json").read_text())
    return {"arch": arch, "model": model, "class_names": meta["class_names"], "meta": meta}


def predict(bundle, rgb01):
    """rgb01: (224,224,3) ค่า 0-1 จาก preprocess.load_any -> (ชื่อคลาส, ความน่าจะเป็นทุกคลาส)"""
    x = preprocess_for(bundle["arch"], rgb01[None])
    probs = bundle["model"].predict(x, verbose=0)[0]
    return bundle["class_names"][int(np.argmax(probs))], probs
