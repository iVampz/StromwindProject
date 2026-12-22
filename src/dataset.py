"""Keras Sequence: อ่านจากดิสก์ทีละ batch ไม่โหลดทั้ง 80GB"""
import numpy as np
from tensorflow.keras.utils import Sequence

from .model import preprocess_for
from .preprocess import load_any


class TyphoonSequence(Sequence):
    def __init__(self, manifest, arch, batch_size=32, shuffle=True, augment=False, **kw):
        super().__init__(**kw)
        self.df, self.arch, self.bs = manifest.reset_index(drop=True), arch, batch_size
        self.shuffle, self.augment = shuffle, augment
        self.idx = np.arange(len(self.df))
        self.on_epoch_end()

    def __len__(self):
        return int(np.ceil(len(self.df) / self.bs))

    def _aug(self, x):  # พลิก/หมุน 90° — ความรุนแรงพายุไม่ขึ้นกับทิศของภาพ
        if np.random.rand() < 0.5:
            x = x[:, ::-1]
        if np.random.rand() < 0.5:
            x = x[::-1]
        return np.rot90(x, np.random.randint(4)).copy()

    def __getitem__(self, i):
        rows = self.df.iloc[self.idx[i * self.bs:(i + 1) * self.bs]]
        xs = [load_any(p, p) for p in rows.path]
        if self.augment:
            xs = [self._aug(x) for x in xs]
        return preprocess_for(self.arch, np.stack(xs)), rows.label.to_numpy()

    def on_epoch_end(self):
        if self.shuffle:
            np.random.shuffle(self.idx)
