"""ไอคอน SVG และตัวช่วยโหลดธีมพายุ — วางไว้ที่ src/ui.py (ใช้ร่วมกับ app.py)"""
import base64
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

_P = {
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "flame": '<path d="M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 .5 1.5 1.5 2 2 2 0-3-1-5 1-8z"/>',
    "cloud": '<path d="M7 18a4 4 0 0 1-.5-8A5.5 5.5 0 0 1 17 8.5 4.5 4.5 0 0 1 17.5 18H7z"/>',
    "arrow": '<path d="M12 4v16M6 14l6 6 6-6"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.5"/><path d="M21 16l-5-5-8 8"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "bars": '<path d="M5 20V10M12 20V4M19 20v-7"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/>',
    "upload": '<path d="M12 16V4M7 9l5-5 5 5M4 20h16"/>',
    "wind": '<path d="M3 8h10a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h7"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
}


@lru_cache(maxsize=None)
def _vortex(arms=3):
    """ก้นหอยพายุหมุน: ตาพายุตรงกลาง + แขนเกลียวโค้งออกจากตา (arms = จำนวนแขน)"""
    import math

    turn = 235 if arms <= 3 else 190
    r0, r1, n = 3.4, 10.6, 22
    out = ['<circle cx="12" cy="12" r="1.3"/>']
    for a in range(arms):
        th = 360 * a / arms
        pts = []
        for k in range(n + 1):
            t = k / n
            r = r0 + (r1 - r0) * t
            ang = math.radians(th + turn * t ** 0.85)
            pts.append(f"{12 + r * math.cos(ang):.1f} {12 + r * math.sin(ang):.1f}")
        out.append('<path d="M' + "L".join(pts) + '"/>')
    return "".join(out)


def icon(name, color="currentColor", size=18, arms=3):
    inner = _vortex(arms) if name == "vortex" else _P[name]
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')


def swap_icon(a, b, size=18):
    """ไอคอนซ้อนสองชั้น (สลับเมื่อเมาส์ชี้ปุ่ม ผ่าน CSS .btn:hover)"""
    ia = icon(a, size=size).replace("<svg ", '<svg class="a" ', 1)
    ib = icon(b, size=size).replace("<svg ", '<svg class="b" ', 1)
    return f'<span class="sw">{ia}{ib}</span>'


@lru_cache(maxsize=1)
def _bg():
    p = ASSETS / "storm_bg.jpg"
    if not p.exists():
        return "linear-gradient(#2a2622,#1a1612)"
    return "url(data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode() + ")"


@lru_cache(maxsize=1)
def theme_css():
    css = (ASSETS / "theme.css").read_text(encoding="utf-8").replace("__BG__", _bg())
    intro = ASSETS / "intro.css"  # สไตล์ของหน้าบทนำ (kinetic + scrollytelling)
    if intro.exists():
        css += "\n" + intro.read_text(encoding="utf-8")
    return "\n".join(line for line in css.splitlines() if line.strip())


def inject_theme():
    import streamlit as st

    st.markdown(f"<style>{theme_css()}</style>", unsafe_allow_html=True)
