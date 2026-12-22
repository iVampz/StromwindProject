"""แปลงภาพ -> array ที่โมเดลกินได้ ใช้ร่วมกันทั้ง 'ตอนเทรน' และ 'ตอนเว็บทำนาย'
(ถ้าสองที่ preprocess ไม่เหมือนกัน ผลทำนายจะเพี้ยน จึงรวมไว้ไฟล์เดียว)"""
import io

import numpy as np
import h5py
from PIL import Image

from . import config as C


def normalize_kelvin(k):
    """K -> [0,1] โดยให้ยอดเมฆเย็น (พายุแรง) = สว่าง"""
    k = np.clip((np.asarray(k, np.float32) - C.T_MIN) / (C.T_MAX - C.T_MIN), 0, 1)
    return 1.0 - k


def read_h5(src):
    """src = พาธ หรือ file-like (เช่นไฟล์ที่อัปโหลดผ่านเว็บ)"""
    with h5py.File(src, "r") as f:
        return f[C.H5_KEY][:]


def read_picture(src):
    """png/jpg -> [0,1] (สมมติว่าเป็นภาพ IR ที่ขาว=เย็น เหมือนภาพเฉลี่ยทั่วไป)"""
    return np.asarray(Image.open(src).convert("L"), np.float32) / 255.0


def to_rgb(a01, size=C.IMG_SIZE):
    a = np.asarray(Image.fromarray(a01.astype(np.float32)).resize((size, size), Image.BILINEAR))
    return np.repeat(a[..., None], 3, axis=-1).astype(np.float32)


def load_any(src, name):
    """รับได้ทั้ง .h5 (แนะนำ) และ .png/.jpg -> (224,224,3) ค่า 0-1"""
    if str(name).lower().endswith((".h5", ".hdf5")):
        return to_rgb(normalize_kelvin(read_h5(src)))
    return to_rgb(read_picture(src))


def load_with_raw(raw_bytes, name):
    """สำหรับเว็บ: คืน (ภาพที่โมเดลใช้ 224x224x3, ค่าอุณหภูมิ K ดิบ หรือ None ถ้าเป็น png/jpg)"""
    buf = io.BytesIO(raw_bytes)
    if str(name).lower().endswith((".h5", ".hdf5")):
        k = read_h5(buf)
        return to_rgb(normalize_kelvin(k)), k
    return to_rgb(read_picture(buf)), None
