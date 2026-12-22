"""ตั้งค่าทั้งโปรเจกต์ไว้ที่เดียว — เปลี่ยนที่นี่ที่เดียว ทั้งเทรนและเว็บจะตามกัน"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# โฟลเดอร์ที่แตก Digital Typhoon แล้ว (ตั้งผ่าน env DT_DATA_DIR ได้)
DATA_DIR = Path(os.environ.get("DT_DATA_DIR", ROOT / "data" / "digital_typhoon"))
WORK = ROOT / "work"        # manifest, split, ผลประเมิน
MODELS = ROOT / "models"    # โมเดลที่เทรนเสร็จ

H5_KEY = "Infrared"
IMG_SIZE = 224
T_MIN, T_MAX = 190.0, 310.0  # ช่วงอุณหภูมิ (K) ที่ใช้ normalize
SEED = 42

# grade ของ Digital Typhoon -> index คลาส  (6, 7 ถูกตัดออก)
# ตรวจนิยาม grade บนเว็บ Digital Typhoon อีกครั้ง และปรับชื่อคลาสให้ตรงกับบทที่ 1
GRADE_TO_CLASS = {2: 0, 3: 1, 4: 2, 5: 3}
CLASS_NAMES = ["TD", "TS", "STS", "TY"]

# คำอธิบายที่แสดงในเว็บ (เกณฑ์ลมตาม JMA: TD <34 kt, TS 34-47, STS 48-63, TY >=64)
CLASS_DETAILS = {
    "TD": "พายุดีเปรสชั่นเขตร้อน (ลมสูงสุด < 34 นอต)",
    "TS": "พายุโซนร้อน (34-47 นอต)",
    "STS": "พายุโซนร้อนกำลังแรง (48-63 นอต)",
    "TY": "พายุไต้ฝุ่น (>= 64 นอต)",
}

# สีประจำคลาสในเว็บ (เย็น -> ร้อน = อ่อน -> แรง)
CLASS_COLORS = {"TD": "#5BB8E8", "TS": "#5FD3A1", "STS": "#F2C94C", "TY": "#EB5757"}
