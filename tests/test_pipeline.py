import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from config import SILVER, GOLD, REPORTS, N_MONTHS, NEAR_M
R = pd.read_parquet(SILVER / "requests.parquet"); S = pd.read_parquet(SILVER / "blocks.parquet")
C = pd.read_parquet(SILVER / "crashes.parquet"); B = pd.read_parquet(GOLD / "blocks.parquet"); P = np.load(GOLD / "panel.npz")

def test_crash_key_unique(): assert C.collision_id.is_unique
def test_block_key_unique(): assert S.segmentid.is_unique
def test_every_crash_has_a_victim(): assert ((C.injured + C.killed) > 0).all()
def test_months_in_range(): assert C.m.min() == 0
def test_hump_blocks_are_feasible():
    g = R[R.got_hump]; assert g.feasible.all() and g.n_humps.ge(1).all() and g.installation_m.notna().all()
def test_controls_never_got_a_hump(): assert S[S.group.ne("hump")].install_m.isna().all()
def test_groups_do_not_overlap(): assert not set(S[S.group.eq("hump")].segmentid) & set(S[S.group.eq("project_block")].segmentid)
def test_panel_shape(): assert all(P[k].shape == (len(B), N_MONTHS) for k in P.files)
def test_outcomes_are_subsets(): assert all((P[k] <= P["all"]).all() for k in ("mid", "ped", "same_street"))
def test_matching_against_brute_force():
    """Recompute 40 blocks with plain point-to-segment geometry."""
    c = C[C.located & C.m.between(0, N_MONTHS - 1)]; x, y = c.x.to_numpy(float), c.y.to_numpy(float)
    for i in np.random.default_rng(1).choice(len(B), 40, replace=False):
        b = B.iloc[i]; dx, dy = b.x2 - b.x1, b.y2 - b.y1
        t = np.clip(((x - b.x1) * dx + (y - b.y1) * dy) / (dx * dx + dy * dy), 0, 1)
        n = (np.hypot(x - b.x1 - t * dx, y - b.y1 - t * dy) <= NEAR_M).sum()
        assert n == P["all"][i].sum()
def test_treated_counts_recomputed():
    r = json.loads((REPORTS / "diagnostics.json").read_text())
    t = B[B.group.eq("hump") & B.install_m.between(36, N_MONTHS - 37)]
    assert len(t) == r["n_treated"]
    pre = sum(P["all"][i, int(m) - 12:int(m)].sum() for i, m in t.install_m.items())
    assert pre == r["treated_counts"]["all"][2]
