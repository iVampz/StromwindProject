"""สร้างโมเดล transfer learning: ResNet-50 / DenseNet-121 + หัวจำแนก 4 คลาส"""
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import DenseNet121, ResNet50
from tensorflow.keras.applications import densenet, resnet50

from . import config as C

ARCHS = {"resnet50": (ResNet50, resnet50.preprocess_input),
         "densenet121": (DenseNet121, densenet.preprocess_input)}


def preprocess_for(arch, rgb01):
    """ค่า 0-1 -> รูปแบบที่ backbone นั้น ๆ ถูกเทรนมา (ใช้ทั้งเทรนและทำนาย)"""
    return ARCHS[arch][1](np.asarray(rgb01, np.float32) * 255.0)


def build_model(arch, n_classes=len(C.CLASS_NAMES), weights="imagenet", dropout=0.3):
    base = ARCHS[arch][0](include_top=False, weights=None if weights in (None, "none") else weights,
                          input_shape=(C.IMG_SIZE, C.IMG_SIZE, 3))
    inp = keras.Input((C.IMG_SIZE, C.IMG_SIZE, 3))
    x = base(inp, training=False)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dropout(dropout, name="drop")(x)
    out = layers.Dense(n_classes, activation="softmax", name="head")(x)
    model = keras.Model(inp, out, name=arch)
    set_fine_tune(model, 0)
    return model


def get_base(model):
    return next(l for l in model.layers if isinstance(l, keras.Model))


def set_fine_tune(model, n_layers):
    """n_layers=0 -> แช่แข็ง backbone ทั้งหมด (เทรนแค่หัว); n>0 -> ปลดล็อกชั้นท้าย n ชั้น (BatchNorm ยังแช่แข็ง)"""
    base = get_base(model)
    base.trainable = n_layers > 0
    for i, l in enumerate(base.layers):
        l.trainable = n_layers > 0 and i >= len(base.layers) - n_layers \
            and not isinstance(l, layers.BatchNormalization)


def compile_model(model, lr):
    model.compile(optimizer=keras.optimizers.Adam(lr),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
