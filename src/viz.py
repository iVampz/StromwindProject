"""ตัวช่วยแสดงภาพบนเว็บ (ไม่เกี่ยวกับการเทรน)"""
import base64
import io

import numpy as np
from PIL import Image

# ภาพอินฟราเรด: พื้นผิว/เมฆต่ำ = เทาเข้ม, เมฆสูง = ขาว, ยอดเมฆเย็นจัด = ฟ้า -> เขียว -> เหลือง -> แดง -> ม่วง
_STOPS = [(185, (0.50, 0.00, 0.50)), (195, (0.85, 0.10, 0.35)), (205, (1.00, 0.45, 0.15)),
          (215, (1.00, 0.85, 0.25)), (225, (0.45, 0.90, 0.45)), (235, (0.35, 0.85, 0.95)),
          (245, (0.90, 0.93, 0.96)), (255, (0.62, 0.68, 0.74)), (270, (0.30, 0.36, 0.42)),
          (285, (0.10, 0.15, 0.20)), (300, (0.02, 0.05, 0.09))]


def ir_enhanced(k):
    """อุณหภูมิ K (2D) -> ภาพสี uint8 เน้นยอดเมฆเย็น"""
    xs = [s[0] for s in _STOPS]
    rgb = np.stack([np.interp(k, xs, [s[1][c] for s in _STOPS]) for c in range(3)], axis=-1)
    return (rgb * 255).astype(np.uint8)


def to_uint8(rgb01):
    return (np.clip(rgb01, 0, 1) * 255).astype(np.uint8)


def img_html(arr, caption=""):
    """ภาพ -> <figure> ฝัง base64 (กว้างเต็มคอลัมน์ ไม่ขึ้นกับเวอร์ชัน Streamlit)"""
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="shot"><img src="data:image/png;base64,{b64}" alt="{caption}">{cap}</figure>'
