"""เนื้อหาบทนำก่อนส่วนอัปโหลด (เลย์เอาต์ bento แน่น + Scrollytelling แบบปักหมุด)
ใช้ร่วมกับ app.py (st.markdown) และหน้าต้นแบบ — สไตล์อยู่ที่ assets/intro.css"""
from src.ui import icon

TONES = ["#5EEAD4", "#FACC15", "#FB923C", "#F43F5E"]
# (คีย์, รหัส, ชื่อไทย, ลมสูงสุดตามเกณฑ์ JMA)
LEVELS = [("td", "TD", "ดีเปรสชัน", "< 34 kt"), ("ts", "TS", "พายุโซนร้อน", "34–47 kt"),
          ("sts", "STS", "โซนร้อนกำลังแรง", "48–63 kt"), ("ty", "TY", "ไต้ฝุ่น", "≥ 64 kt")]

# (ไอคอน, หัวข้อ, เนื้อหา) — อ้างอิงหัวข้อ 2.1 ของบทที่ 2
STEPS = [
    ("pin", "บริเวณที่พายุเกิด",
     "ก่อตัวเหนือมหาสมุทรเขตร้อนที่ละติจูดราว 5–20° เหนือและใต้ แปซิฟิกตะวันตกรวมทะเลจีนใต้ชุกที่สุดในโลก"),
    ("flame", "น้ำทะเลต้องอุ่นพอ",
     "ผิวน้ำทะเลสูงกว่า 26–27 °C และอากาศสงบ ทำให้น้ำระเหยเป็นไอจำนวนมาก พบบ่อยช่วง มิ.ย.–พ.ย. ในซีกโลกเหนือ"),
    ("cloud", "ไอน้ำกลั่นตัวเป็นเมฆ",
     "ไอน้ำลอยสูงแล้วกลั่นตัว ปล่อยความร้อนแฝง อากาศเหนือน้ำอุ่นลอยขึ้น เกิดหย่อมความกดอากาศต่ำ คือดีเปรสชัน (TD)"),
    ("vortex", "แรงคอริออลิสทำให้หมุนวน",
     "ลมพัดเข้าหาศูนย์กลางความกดอากาศต่ำแล้วถูกเบี่ยงให้หมุนวน ใกล้เส้นศูนย์สูตรแรงนี้น้อยมาก พายุจึงไม่เกิด"),
    ("layers", "จากดีเปรสชันสู่ไต้ฝุ่น",
     "ได้พลังงานจากทะเลอุ่นต่อเนื่อง ระบบแรงขึ้นตามลมสูงสุด TD → TS → STS → TY คือ 4 ระดับที่โมเดลเรียนรู้จำแนก"),
]

ING = [
    ("flame", "เงื่อนไขที่ 1", "ทะเลอุ่น", '<span class="cnt"></span>–27 °C', "ผิวน้ำทะเลต้องอุ่นพอให้น้ำระเหยเป็นไอจำนวนมาก"),
    ("cloud", "เงื่อนไขที่ 2", "อากาศชื้น", "ไอน้ำ → เมฆ", "ไอน้ำกลั่นตัวปล่อยความร้อนแฝง เป็นพลังงานขับเคลื่อนพายุ"),
    ("vortex", "เงื่อนไขที่ 3", "โลกหมุน", "5°–20° N/S", "แรงคอริออลิสต้องมากพอจะทำให้ลมหมุนวน จึงไม่เกิดใกล้เส้นศูนย์สูตร"),
]
RING_TEXT = "WESTERN NORTH PACIFIC • TYPHOON • " * 2


def _ring():
    n = len(RING_TEXT)
    return "".join(f'<i style="--a:{k * 360 / n:.2f}deg">{"&nbsp;" if ch == " " else ch}</i>'
                   for k, ch in enumerate(RING_TEXT))


def _hero():
    chip = 'style="background:rgba(255,240,225,.10);color:var(--ink);border:1px solid var(--edge)"'
    main = (
        '<div class="hx-main g3">'
        f'<div class="kx-eyebrow">{icon("vortex", "#7DD3FC", 18, arms=3)}ความเป็นมา · พายุหมุนเขตร้อนแปซิฟิกตะวันตก</div>'
        '<div class="kx-title" role="heading" aria-level="2" aria-label="ทะเลอุ่น อากาศชื้น โลกหมุน เท่ากับ พายุ">'
        '<span class="kx-line" aria-hidden="true"><span class="kx-w kw-s" style="--d:0;--c:#FB923C">ทะเลอุ่น</span>'
        '<span class="kx-w kx-op" style="--d:1">+</span><span class="kx-w kw-s" style="--d:2;--c:#7DD3FC">อากาศชื้น</span></span>'
        '<span class="kx-line" aria-hidden="true"><span class="kx-w kx-op" style="--d:3">+</span>'
        '<span class="kx-w kw-s" style="--d:4;--c:#FACC15">โลกหมุน</span><span class="kx-w kx-op" style="--d:5">=</span>'
        '<span class="kx-w kw-s" style="--d:6;--c:#F43F5E">พายุ</span>'
        f'<span class="kx-w kx-gl" style="--d:7">{icon("vortex", "#F43F5E", 100, arms=5)}</span></span></div>'
        '<p class="kx-sub">สามเงื่อนไขที่มารวมกันจนกลายเป็นพายุหมุนเขตร้อน ในทะเลแปซิฟิกตะวันตก '
        'แหล่งกำเนิดพายุที่ชุกที่สุดของโลก</p>'
        f'<div style="display:flex;flex-wrap:wrap;gap:8px"><span class="chip" {chip}>{icon("calendar", size=14)}มิ.ย. – พ.ย.</span>'
        f'<span class="chip" {chip}>{icon("pin", size=14)}ราว 25–30 ลูกต่อปี</span>'
        f'<span class="chip" {chip}>{icon("layers", size=14)}TD → TS → STS → TY</span></div></div>'
    )
    orbit = (
        '<div class="hx-orbit g2"><div class="orbit" aria-hidden="true">'
        f'<div class="ring">{_ring()}</div><div class="orbit-g">{icon("vortex", "#7DD3FC", 84, arms=5)}</div></div>'
        '<div class="orbit-cap"><b>แปซิฟิกตะวันตก</b>รวมทะเลจีนใต้ แหล่งก่อตัวของพายุหมุนเขตร้อนที่ชุกที่สุดในโลก</div></div>'
    )
    return f'<section class="hx">{main}{orbit}</section>'


def _ingredients():
    cards = "".join(
        f'<div class="g2 ing"><div class="ing-top"><div class="n">{icon(ic, size=20)}</div>'
        f'<div><small>{k}</small><div class="ing-h">{h}</div></div></div>'
        f'<b class="ing-fig">{fig}</b><p>{t}</p></div>'
        for ic, k, h, fig, t in ING
    )
    facts = (
        '<div class="facts g1">'
        f'<div class="fact">{icon("calendar", size=22)}<div><small>ช่วงที่พบบ่อย (ซีกโลกเหนือ)</small><b>มิถุนายน – พฤศจิกายน</b></div></div>'
        f'<div class="fact">{icon("pin", size=22)}<div><small>แหล่งกำเนิดที่ชุกที่สุดในโลก</small><b>ราว 25–30 ลูกต่อปี</b></div></div>'
        f'<div class="fact">{icon("layers", size=22)}<div><small>ระดับที่เว็บนี้จำแนก</small><b>TD → TS → STS → TY</b></div></div>'
        '</div>'
    )
    return f'<section class="ings">{cards}</section>{facts}'


def _story():
    pts = "".join(f'<i class="pt" style="--l:{l}%;--i:{k}"></i>' for k, l in enumerate([9, 22, 35, 48, 61, 74, 87]))
    gls = "".join(f'<div class="gl gl-{k}"><i>{icon("vortex", TONES[n], 100, arms=n + 2)}</i></div>'
                  for n, (k, _, _, _) in enumerate(LEVELS))
    labs = (
        '<span class="lab band-l">5°–20°N</span><span class="lab warm-l">น้ำอุ่น 26–27 °C+</span>'
        '<span class="lab eq-l">เส้นศูนย์สูตร · แรงคอริออลิสน้อยมาก</span>'
        '<span class="lab hi" style="left:20%;top:63%">ทะเลจีนใต้</span>'
        '<span class="lab hi" style="left:68%;top:63%">แปซิฟิกตะวันตก</span>'
        '<span class="lab" style="left:31.8%;top:52%">ฟิลิปปินส์</span><span class="lab" style="left:30.6%;top:30%">ไต้หวัน</span>'
        '<span class="lab" style="left:50.6%;top:12%">ญี่ปุ่น</span><span class="lab hi" style="left:7.06%;top:48.5%">ไทย</span>'
    )
    lvs = "".join(
        f'<div class="lv lv-{k}" style="--c:{TONES[n]}">{icon("vortex", TONES[n], 24, arms=n + 2)}'
        f'<div><b>{code}</b><small>{th}</small><em>ลม {wind}</em></div></div>'
        for n, (k, code, th, wind) in enumerate(LEVELS)
    )
    visual = (
        '<div class="visual"><div class="map" role="img" aria-label="แผนที่แปซิฟิกตะวันตกแสดงแนวละติจูด 5 ถึง 20 องศาเหนือที่พายุก่อตัว">'
        f'<div class="band"></div><div class="warm"></div><div class="pts">{pts}</div><div class="eq"></div>'
        f'<span class="dot"></span>{labs}{gls}</div>'
        f'<div class="lvs">{lvs}</div><div class="prog"><i></i></div>'
        '<p class="cap">แผนผังเชิงแนวคิด: ตำแหน่งและขนาดพายุไม่ใช่ข้อมูลจริง · เกณฑ์ลมสูงสุดตาม JMA (kt = นอต)</p></div>'
    )
    items = "".join(
        f'<div class="si si-{k}"><div class="si-t"><div class="n">{icon(ic, size=18)}</div>'
        f'<div><small>ขั้นที่ {k + 1}</small><b>{h}</b></div></div><p class="si-p">{t}</p></div>'
        for k, (ic, h, t) in enumerate(STEPS)
    )
    panel = f'<div class="panel"><div class="panel-h">5 ขั้นตอนการก่อตัว · เลื่อนเพื่อดูต่อ</div>{items}</div>'
    return f'<section class="story"><div class="stage">{visual}{panel}</div></section>'


def _bridge():
    return (
        '<section class="g3 bridge" style="--tone:#7DD3FC"><div>'
        '<div class="big" role="heading" aria-level="2">ถึงตาคุณ ลองให้ AI อ่านพายุ</div>'
        '<p>อัปโหลดภาพถ่ายดาวเทียมของพายุ ให้โมเดลทั้งสองประเมินระดับความรุนแรงและแสดงบริเวณที่ใช้ตัดสินใจ</p></div>'
        f'<div class="arrow">{icon("arrow", size=26)}</div></section>'
    )


def intro_html():
    """HTML บรรทัดเดียว ไม่มีบรรทัดว่าง (st.markdown จะไม่ตัดบล็อกกลางคัน)"""
    return '<div class="intro">' + _hero() + _ingredients() + _story() + _bridge() + "</div>"
