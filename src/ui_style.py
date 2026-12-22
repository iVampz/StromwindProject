"""
src/ui_style.py - ขยาย UI + เบลอพื้นหลังให้ละมุน (เรียกใช้ต่อจาก inject_theme())

    from src.ui_style import inject_ui_style
    inject_theme()
    inject_ui_style()                      # หารูปพื้นหลังใน assets/ ให้อัตโนมัติ
    inject_ui_style("assets/storm.jpg")    # หรือระบุเอง
"""
import base64
import io
import mimetypes
from functools import lru_cache
from pathlib import Path

# ---------------------------------------------------------------- ค่าปรับแต่ง
UI_SCALE = 1.3          # ขนาด UI: 1.0 = เดิม, 1.3 = ใหญ่ขึ้น 30%
BG_BLUR = 0.35          # เบลอพื้นหลัง 35%  (ปรับได้ 0.30 - 0.40)
BG_BLUR_MAX_PX = 40     # 100% = 40px  ->  35% = 14px
BG_BRIGHTNESS = 0.82    # ความสว่างพื้นหลัง (ต่ำ = มืดนุ่มขึ้น)
BG_DRIFT = True         # พื้นหลังค่อยๆ ไหลช้าๆ ให้ดูละมุน
SIDEBAR_GLASS = True    # Sidebar เป็นกระจกฝ้าโปร่งแสง
# ---------------------------------------------------------------------------

_ROOT = Path(__file__).resolve().parent.parent
_IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
_PREFER = ("bg", "background", "storm", "supercell", "cloud", "hero", "typhoon")
_AVOID = ("logo", "icon", "favicon", "sample", "example", "test")


def find_bg_image():
    """หารูปพื้นหลังใน assets/ : ชื่อที่ตรงคำว่า bg/storm/... ก่อน แล้วเลือกไฟล์ใหญ่สุด"""
    folder = _ROOT / "assets"
    if not folder.is_dir():
        return None
    imgs = [p for p in folder.rglob("*")
            if p.suffix.lower() in _IMG_EXT and not any(a in p.name.lower() for a in _AVOID)]
    if not imgs:
        return None
    imgs.sort(key=lambda p: (any(k in p.name.lower() for k in _PREFER), p.stat().st_size),
              reverse=True)
    return imgs[0]


@lru_cache(maxsize=4)
def _image_to_data_uri(path, max_width=1920):
    """แปลงรูปเป็น data URI (ย่อรูปก่อน เพราะรูปที่เบลอไม่ต้องใช้ความละเอียดสูง)"""
    p = Path(path)
    raw = p.read_bytes()
    mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
    try:
        from PIL import Image

        img = Image.open(io.BytesIO(raw)).convert("RGB")
        if img.width > max_width:
            img = img.resize((max_width, round(img.height * max_width / img.width)))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        raw, mime = buf.getvalue(), "image/jpeg"
    except Exception:  # noqa: BLE001
        pass  # ไม่มี PIL ก็ใช้ไฟล์เดิม
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


_BG_CSS = """
/* ================= พื้นหลังเบลอละมุน ================= */
.stApp{ isolation:isolate; background:#0d0a08 !important; }
.stApp::before{
  content:""; position:fixed; inset:-6%; z-index:-2;
  background-image: __BG__;
  background-size:cover; background-position:center; background-repeat:no-repeat;
  filter: blur(var(--bg-blur)) saturate(1.08) brightness(__BRIGHT__);
  transform: scale(1.06);
  will-change: transform;
  __DRIFT__
}
.stApp::after{
  content:""; position:fixed; inset:0; z-index:-1; pointer-events:none;
  background:
    radial-gradient(120% 90% at 50% 25%, rgba(255,190,120,.10), transparent 60%),
    linear-gradient(180deg, rgba(10,8,6,.12), rgba(10,8,6,.55));
}
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"]{ background:transparent !important; }
@keyframes soft-drift{
  0%  { transform: scale(1.06) translate3d(0,0,0); }
  100%{ transform: scale(1.13) translate3d(-1.5%,-1%,0); }
}
@media (prefers-reduced-motion:reduce){ .stApp::before{ animation:none !important } }
"""

_UI_CSS = """
/* ================= ขยาย UI ================= */
[data-testid="stMainBlockContainer"]{
  max-width:100% !important;
  padding:2rem 3rem 4rem !important;
  zoom:var(--ui-scale);
}
section[data-testid="stSidebar"]{ width:400px !important; min-width:400px !important; }
[data-testid="stSidebarUserContent"]{ zoom:var(--ui-scale); }
__SIDEBAR__

/* ================= เฟดเข้านุ่มๆ ================= */
@keyframes soft-in{ from{ opacity:0; transform:translateY(22px); } to{ opacity:1; transform:none; } }
[data-testid="stMain"] [data-testid="stElementContainer"],
[data-testid="stSidebarUserContent"] [data-testid="stElementContainer"]{
  animation: soft-in .7s cubic-bezier(.2,.7,.2,1) backwards;
}
[data-testid="stElementContainer"]:nth-child(1){ animation-delay:.05s }
[data-testid="stElementContainer"]:nth-child(2){ animation-delay:.12s }
[data-testid="stElementContainer"]:nth-child(3){ animation-delay:.19s }
[data-testid="stElementContainer"]:nth-child(4){ animation-delay:.26s }
[data-testid="stElementContainer"]:nth-child(5){ animation-delay:.33s }
[data-testid="stElementContainer"]:nth-child(n+6){ animation-delay:.4s }

@media (max-width:900px){ :root{ --ui-scale:1 } }
@media (prefers-reduced-motion:reduce){ [data-testid="stElementContainer"]{ animation:none !important } }
"""

_SIDEBAR_GLASS_CSS = """
section[data-testid="stSidebar"]{
  background:rgba(18,13,10,.70) !important;
  -webkit-backdrop-filter:blur(18px); backdrop-filter:blur(18px);
}
[data-testid="stSidebarContent"]{ background:transparent !important; }
"""


def build_css(bg_image=None, scale=UI_SCALE, blur=BG_BLUR, blur_max_px=BG_BLUR_MAX_PX,
              brightness=BG_BRIGHTNESS, drift=BG_DRIFT, sidebar_glass=SIDEBAR_GLASS):
    """คืนสตริง CSS (แยกไว้เพื่อทดสอบได้โดยไม่ต้องเปิด Streamlit)
    ถ้าไม่พบรูปพื้นหลัง จะไม่แตะพื้นหลังเดิม (ทำเฉพาะขยาย UI)"""
    css = f":root{{ --ui-scale:{scale}; --bg-blur:{blur * blur_max_px:g}px; }}\n"
    if bg_image and Path(bg_image).is_file():
        css += (
            _BG_CSS.replace("__BG__", f'url("{_image_to_data_uri(str(bg_image))}")')
            .replace("__BRIGHT__", str(brightness))
            .replace("__DRIFT__", "animation: soft-drift 40s ease-in-out infinite alternate;" if drift else "")
        )
    css += _UI_CSS.replace("__SIDEBAR__", _SIDEBAR_GLASS_CSS if sidebar_glass else "")
    return f"<style>{css}</style>"


def inject_ui_style(bg_image=None, **kwargs):
    """เรียกครั้งเดียว ต่อจาก inject_theme()"""
    import streamlit as st

    if bg_image is None:
        bg_image = find_bg_image()
    elif not Path(bg_image).is_absolute():
        bg_image = _ROOT / bg_image
    st.markdown(build_css(bg_image, **kwargs), unsafe_allow_html=True)
