"""สร้างตารางดัชนี (path, storm_id, grade, label) จาก CSV + ไฟล์ .h5 แล้วแบ่ง train/val/test ตามพายุ"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C

COLS = ["year", "month", "day", "hour", "grade", "lat", "lng", "pressure", "wind", "file_1"]


def build_manifest(root=C.DATA_DIR, grade_to_class=C.GRADE_TO_CLASS):
    root = Path(root)
    h5_by_name = {p.name: p for p in root.rglob("*.h5")}
    if not h5_by_name:
        raise FileNotFoundError(f"ไม่พบไฟล์ .h5 ใน {root} (ตั้ง DT_DATA_DIR หรือวางข้อมูลใน data/digital_typhoon)")
    parts = []
    for csv in sorted(root.rglob("*.csv")):
        if not csv.stem.isdigit():  # อ่านเฉพาะ CSV ของพายุ เช่น 197830.csv
            continue
        df = pd.read_csv(csv, usecols=COLS)
        df = df[df.file_1.notna() & df.grade.isin(grade_to_class)].copy()
        df["storm_id"] = csv.stem
        df["path"] = df.file_1.map(h5_by_name)
        df["label"] = df.grade.map(grade_to_class)
        parts.append(df.dropna(subset=["path"]))
    if not parts:
        raise FileNotFoundError(f"ไม่พบ CSV ของพายุ (ชื่อเป็นตัวเลข เช่น 197830.csv) ใน {root}")
    out = pd.concat(parts, ignore_index=True)
    out["path"] = out.path.astype(str)
    return out


def split_by_storm(df, fracs=(0.7, 0.15, 0.15), seed=C.SEED):
    """แบ่งตามพายุ ไม่ใช่ตามภาพ เพื่อกันข้อมูลรั่วไหล (ภาพพายุลูกเดียวกันแทบเหมือนกัน)"""
    storms = np.array(sorted(df.storm_id.unique()))
    np.random.default_rng(seed).shuffle(storms)
    n1 = int(len(storms) * fracs[0])
    n2 = n1 + int(len(storms) * fracs[1])
    pick = lambda ids: df[df.storm_id.isin(ids)].reset_index(drop=True)
    return pick(storms[:n1]), pick(storms[n1:n2]), pick(storms[n2:])


def load_or_build(limit_storms=None, rebuild=False, stride=1):
    """คืน (train, val, test) และเซฟ work/manifest.csv + work/split_*.csv"""
    C.WORK.mkdir(exist_ok=True)
    mpath = C.WORK / "manifest.csv"
    if rebuild or not mpath.exists():
        build_manifest().to_csv(mpath, index=False)
    df = pd.read_csv(mpath, dtype={"storm_id": str})
    if limit_storms:  # โหมดทดลองเร็ว ๆ
        keep = np.array(sorted(df.storm_id.unique()))
        np.random.default_rng(C.SEED).shuffle(keep)
        df = df[df.storm_id.isin(keep[:limit_storms])]
    if stride > 1:  # เลือกทุก ๆ N ภาพของแต่ละพายุ (ภาพติดกันแทบเหมือนกัน เทรนเร็วขึ้น N เท่า)
        df = df.sort_values(["storm_id", "year", "month", "day", "hour"])
        df = df[df.groupby("storm_id").cumcount() % stride == 0]
    train, val, test = split_by_storm(df)
    for name, part in zip(("train", "val", "test"), (train, val, test)):
        part.to_csv(C.WORK / f"split_{name}.csv", index=False)
    return train, val, test
