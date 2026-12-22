"""Grad-CAM: ไฮไลต์ส่วนของภาพที่โมเดลใช้ตัดสิน"""
import matplotlib
import numpy as np
import tensorflow as tf
from PIL import Image

from .model import get_base, preprocess_for


def gradcam(bundle, rgb01, class_idx=None):
    model, arch = bundle["model"], bundle["arch"]
    base = get_base(model)
    head = model.layers[model.layers.index(base) + 1:]
    x = tf.convert_to_tensor(preprocess_for(arch, rgb01[None]))
    with tf.GradientTape() as tape:
        conv = base(x, training=False)
        tape.watch(conv)
        y = conv
        for layer in head:
            y = layer(y, training=False)
        if class_idx is None:
            class_idx = int(tf.argmax(y[0]))
        score = y[:, class_idx]
    grads = tape.gradient(score, conv)
    w = tf.reduce_mean(grads, axis=(1, 2))
    cam = tf.nn.relu(tf.reduce_sum(conv * w[:, None, None, :], axis=-1))[0].numpy()
    return cam / (cam.max() + 1e-8)


def overlay(rgb01, cam, alpha=0.45):
    size = rgb01.shape[0]
    cam = np.asarray(Image.fromarray(cam.astype(np.float32)).resize((size, size), Image.BILINEAR))
    heat = matplotlib.colormaps["jet"](cam)[..., :3]
    return (np.clip((1 - alpha) * rgb01 + alpha * heat, 0, 1) * 255).astype(np.uint8)
