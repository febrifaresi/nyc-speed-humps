import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from config import GOLD, REPORTS
R = json.loads((REPORTS / "effect.json").read_text()); B = pd.read_parquet(GOLD / "blocks.parquet")
P = np.load(GOLD / "panel.npz")["all"]; Q = np.load(GOLD / "pairs_main.npy")

def test_five_controls_each(): assert (np.unique(Q[:, 0], return_counts=True)[1] == 5).all()
def test_controls_are_untreated_in_window():
    c = B.install_m.astype(float).to_numpy()[Q[:, 1]]; assert np.all(np.isnan(c) | (c > Q[:, 2] + 37))
def test_exact_match():
    for col in (B.geoboroughname, B.trafficdirection.isin(["A", "W"])): assert (col.to_numpy()[Q[:, 0]] == col.to_numpy()[Q[:, 1]]).all()
def test_main_effect_by_plain_loops():
    s = [0, 0, 0, 0]
    for i, j, m in Q:
        for k, (b, w) in enumerate(((i, (m - 36, m)), (i, (m + 1, m + 37)), (j, (m - 36, m)), (j, (m + 1, m + 37)))): s[k] += P[b, w[0]:w[1]].sum()
    assert abs((s[1] / s[0]) / (s[3] / s[2]) - 1 - R["main|all"][0]) < 1e-3
def test_main_placebo_is_null():
    e, lo, hi = R["placebo"]["main|all"]; assert lo < 0 < hi
