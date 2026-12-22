"""streamlit run app.py  — เว็บอัปโหลดภาพพายุ -> ทำนายด้วยทุกโมเดลพร้อมกัน (UI ธีมพายุ)"""
from html import escape

import numpy as np
import streamlit as st

from src import config as C
from src.preprocess import load_any
from src.intro import intro_html
from src.ui import icon, inject_theme
from src.ui_style import inject_ui_style

st.set_page_config(page_title="Typhoon Intensity Classifier", page_icon="🌀", layout="wide",
                   initial_sidebar_state="expanded")
inject_theme()  # CSS ธีมอยู่ที่ assets/theme.css (กระจกฝ้า 3 ระดับ + hover effects)
inject_ui_style()  # ขยาย UI + เบลอพื้นหลังละมุน (ปรับค่าที่ src/ui_style.py)

TONES = ["#5EEAD4", "#FACC15", "#FB923C", "#F43F5E"]  # อ่อน -> แรง ตามลำดับคลาส
PRETTY = {"resnet50": "ResNet-50", "densenet121": "DenseNet-121"}


def tone(i, n):
    return TONES[0] if n <= 1 else TONES[round(i * (len(TONES) - 1) / (n - 1))]


def title(name, text):
    return f'<p class="ctitle">{icon(name)}{text}</p>'


def arms_for(i, n):
    """ยิ่งรุนแรง แขนเกลียวพายุยิ่งมาก (2-5 แขน)"""
    return 2 + round(i * 3 / max(n - 1, 1))


def pretty(arch):
    return PRETTY.get(arch, arch)


st.markdown(
    f'<div class="topbar"><div class="logo">{icon("vortex", "#7DD3FC", 36, arms=5)}</div><div>'
    '<h1 class="ttl">จำแนกความรุนแรงพายุหมุนเขตร้อน</h1>'
    '<p class="sub">จากภาพถ่ายดาวเทียม · เปรียบเทียบผลจากทุกโมเดลพร้อมกัน</p></div>'
    f'<span class="pill">{icon("wind", size=14)}เพื่อการวิจัย</span></div>',
    unsafe_allow_html=True,
)

# ย้ายการ import TensorFlow มาหลังตั้งค่าหน้า เพื่อให้หน้าเว็บขึ้นเร็ว
from src.gradcam import gradcam, overlay  # noqa: E402
from src.predict import available_models, load_bundle, predict  # noqa: E402


@st.cache_resource
def get_bundle(arch):
    return load_bundle(arch)


models = available_models()
if not models:
    st.error("ยังไม่มีโมเดลในโฟลเดอร์ models/ — รัน `python -m src.train --arch resnet50` ก่อน")
    st.stop()

# ---------- แถบข้าง ----------
with st.sidebar:
    st.markdown(f'<div class="sh">{icon("sliders")}ตั้งค่า</div>', unsafe_allow_html=True)
    show_cam = st.checkbox("แสดง Grad-CAM", value=True)
    show_intro = st.checkbox("แสดงบทนำ (ความเป็นมาของพายุ)", value=True)
    st.caption("โมเดลที่ใช้ทำนาย: " + ", ".join(pretty(m) for m in models))
    st.markdown(f'<div class="sh" style="margin-top:20px">{icon("layers")}ระดับความรุนแรง</div>', unsafe_allow_html=True)
    labels = list(getattr(C, "CLASS_DETAILS", {}).keys())
    st.markdown(
        "".join(f'<div class="lg">{icon("vortex", tone(i, len(labels)), 18, arms=arms_for(i, len(labels)))}{escape(str(n))}</div>'
                for i, n in enumerate(labels)),
        unsafe_allow_html=True,
    )
    st.caption("แนะนำให้อัปโหลดไฟล์ .h5 (ค่าอุณหภูมิจริง) ไฟล์ png/jpg เป็นการประมาณ ความแม่นยำอาจลดลง")

# ---------- บทนำ: Kinetic typography -> Scrollytelling -> ส่วนอัปโหลด ----------
if show_intro:
    st.markdown(intro_html(), unsafe_allow_html=True)

# ---------- อัปโหลด ----------
st.markdown(f'<div class="sh">{icon("upload")}อัปโหลดภาพพายุ (.h5 แนะนำ · png · jpg)</div>', unsafe_allow_html=True)
up = st.file_uploader("อัปโหลดภาพพายุ", type=["h5", "png", "jpg", "jpeg"], label_visibility="collapsed")

if up is None:
    steps = [
        ("upload", "อัปโหลดภาพ", "เลือกไฟล์ภาพพายุ แนะนำ .h5 เพื่อความแม่นยำสูงสุด"),
        ("cpu", "ทำนายพร้อมกัน", "ระบบรันทุกโมเดล (ResNet-50 และ DenseNet-121) ในครั้งเดียว"),
        ("target", "เปรียบเทียบผล", "ดูว่าโมเดลเห็นตรงกันหรือไม่ พร้อม Grad-CAM ของแต่ละโมเดล"),
    ]
    for col, (ic, head, text) in zip(st.columns(3), steps):
        col.markdown(
            f'<div class="g2"><div class="n">{icon(ic, size=20)}</div><strong>{head}</strong>'
            f'<p style="margin:6px 0 0;font-size:.88rem;color:var(--mut)">{text}</p></div>',
            unsafe_allow_html=True,
        )
    st.stop()

# ---------- ทำนายทุกโมเดล ----------
try:
    img = load_any(up, up.name)  # preprocess ชุดเดียวกับตอนเทรน
except Exception as e:  # noqa: BLE001
    st.error(f"อ่านไฟล์ไม่สำเร็จ: {e}")
    st.stop()

results = []
with st.spinner("กำลังวิเคราะห์ภาพด้วยทุกโมเดล..."):
    for arch in models:
        try:
            bundle = get_bundle(arch)
            label, probs = predict(bundle, img)
            results.append({"arch": arch, "bundle": bundle, "label": str(label),
                            "probs": np.asarray(probs, dtype=float).ravel()})
        except Exception as e:  # noqa: BLE001
            results.append({"arch": arch, "error": str(e)})
ok = [r for r in results if "error" not in r]

for r in ok:
    names = [str(n) for n in r["bundle"]["class_names"]]
    r["names"] = names
    r["idx"] = names.index(r["label"]) if r["label"] in names else int(np.argmax(r["probs"]))
    r["color"] = tone(r["idx"], len(names))
    r["conf"] = r["probs"][r["idx"]]

# ---------- สรุปผล + ภาพนำเข้า ----------
src_note = "ไฟล์ .h5 (อุณหภูมิจริง)" if up.name.lower().endswith(".h5") else "ภาพ png/jpg (ค่าประมาณ)"
top_a, top_b = st.columns([1, 2])
with top_a, st.container(key="card-img"):
    st.markdown(title("image", "ภาพนำเข้า (ยอดเมฆเย็น = สว่าง)"), unsafe_allow_html=True)
    st.image(img, clamp=True, use_container_width=True)

with top_b, st.container(key="card-sum"):
    if len(ok) > 1:
        agree = len({r["label"] for r in ok}) == 1
        c = "#5EEAD4" if agree else "#FACC15"
        msg = (f"ทุกโมเดลทำนายตรงกัน: {escape(ok[0]['label'])}" if agree
               else "โมเดลทำนายไม่ตรงกัน — ควรตรวจภาพประกอบเพิ่มเติม")
        st.markdown(f'<div class="verdict">{icon("bolt", c, 22)}<span style="color:{c}">{msg}</span></div>',
                    unsafe_allow_html=True)
    elif ok:
        st.markdown(title("bolt", "ผลทำนาย"), unsafe_allow_html=True)
    rows = "".join(
        f'<div class="cmp-row"><span class="m">{icon("cpu", size=16)}{escape(pretty(r["arch"]))}</span>'
        f'<b style="color:{r["color"]}">{escape(r["label"])}</b><span>{r["conf"] * 100:.1f}%</span></div>'
        for r in ok
    )
    st.markdown(rows, unsafe_allow_html=True)
    st.markdown(f'<p style="margin:10px 0 0;font-size:.8rem;color:var(--mut)">แหล่งข้อมูล: {src_note}</p>',
                unsafe_allow_html=True)

# ---------- รายละเอียดของแต่ละโมเดล เรียงข้างกัน ----------
cols = st.columns(len(results))
for k, (col, r) in enumerate(zip(cols, results)):
    with col:
        st.markdown(f'<div class="sh" style="margin-top:8px">{icon("cpu")}{escape(pretty(r["arch"]))}</div>',
                    unsafe_allow_html=True)
        if "error" in r:
            st.error(f"โมเดลนี้ทำนายไม่สำเร็จ: {r['error']}")
            continue
        color = r["color"]
        st.markdown(
            f'<div class="g3 hero" style="--tone:{color}"><div style="flex:1">'
            f'<span class="chip" style="background:{color}26;color:{color};border:1px solid {color}66">'
            f'{icon("bolt", color, 14)}ผลทำนายสูงสุด</span>'
            f"<h2>{escape(r['label'])}</h2><p>{escape(C.CLASS_DETAILS.get(r['label'], ''))}</p></div>"
            f'<div class="conf"><b>{r["conf"] * 100:.1f}%</b><small>ความมั่นใจ</small></div></div>',
            unsafe_allow_html=True,
        )
        if show_cam:
            with st.container(key=f"card-cam-{k}"):
                st.markdown(title("target", "Grad-CAM"), unsafe_allow_html=True)
                try:
                    st.image(overlay(img, gradcam(r["bundle"], img)), use_container_width=True)
                except Exception as e:  # noqa: BLE001
                    st.info(f"สร้าง Grad-CAM ไม่สำเร็จ: {e}")
        n = len(r["names"])
        bars = "".join(
            f'<div class="bar-row{" top" if i == r["idx"] else ""}" style="--c:{tone(i, n)}">'
            f'<div class="bar-head"><span>{icon("vortex", tone(i, n), 16, arms=arms_for(i, n))}{escape(nm)}</span>'
            f"<b>{p * 100:.1f}%</b></div>"
            f'<div class="bar-track"><div class="bar-fill" '
            f'style="width:{max(p * 100, 0.5):.1f}%;background:{tone(i, n)}"></div></div></div>'
            for i, (nm, p) in enumerate(zip(r["names"], r["probs"]))
        )
        with st.container(key=f"card-prob-{k}"):
            st.markdown(title("bars", "ความน่าจะเป็นแต่ละระดับ"), unsafe_allow_html=True)
            st.markdown(bars, unsafe_allow_html=True)

st.caption("เครื่องมือเพื่อการวิจัย ไม่ใช่ข้อมูลพยากรณ์ทางการ")
