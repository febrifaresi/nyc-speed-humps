"""Attach crashes to blocks and build block x month matrices (three outcomes)."""
import numpy as np
import pandas as pd
import shapely
from config import SILVER, GOLD, N_MONTHS, NEAR_M, CORNER_M

def main():
    b = pd.read_parquet(SILVER / "blocks.parquet")
    b = b[b.usable].reset_index(drop=True)
    c = pd.read_parquet(SILVER / "crashes.parquet")
    c = c[c.located & c.m.between(0, N_MONTHS - 1)].reset_index(drop=True)
    lines = shapely.linestrings(np.stack([b[["x1", "y1"]].to_numpy(float), b[["x2", "y2"]].to_numpy(float)], axis=1))
    tree = shapely.STRtree(lines)
    ci, bi = tree.query(shapely.points(c.x, c.y), predicate="dwithin", distance=NEAR_M)
    al = shapely.line_locate_point(lines[bi], shapely.points(c.x.to_numpy()[ci], c.y.to_numpy()[ci]))
    p = pd.DataFrame({"block": bi, "crash": ci, "m": c.m.to_numpy(int)[ci]})
    p["mid"] = (al > CORNER_M) & (al < b.length_m.to_numpy()[bi] - CORNER_M)
    st = b.on_street.fillna("").to_numpy()[bi]
    on, cr = c.on_street.fillna("").to_numpy()[ci], c.cross_street.fillna("").to_numpy()[ci]
    p["same_street"] = on == st
    p["either_street"] = p.same_street | (cr == st)
    p["ped"] = c.ped.to_numpy()[ci] > 0
    p.to_parquet(GOLD / "crash_block.parquet")
    out = {}
    for name, mask in {"all": np.ones(len(p), bool), "same_street": p.same_street, "mid": p.mid,
                       "ped": p.ped}.items():
        a = np.zeros((len(b), N_MONTHS), np.float32)
        q = p[mask]; np.add.at(a, (q.block.to_numpy(), q.m.to_numpy()), 1); out[name] = a
    np.savez_compressed(GOLD / "panel.npz", **out)
    # first leading-pedestrian-interval signal within 30 m of either corner
    l = pd.read_parquet(SILVER / "lpi.parquet")
    t = shapely.STRtree(shapely.points(l.x, l.y)); first = np.full(len(b), np.inf)
    for e in ("1", "2"):
        i, j = t.query(shapely.points(b["x" + e], b["y" + e]), predicate="dwithin", distance=30)
        np.minimum.at(first, i, l.lpi_m.to_numpy(float)[j])
    b["lpi_m"] = np.where(np.isinf(first), np.nan, first)
    b.to_parquet(GOLD / "blocks.parquet")
    print(f"links {len(p):,}; mid {p.mid.sum():,}; same street {p.same_street.sum():,}; either {p.either_street.mean():.1%}")

if __name__ == "__main__":
    main()
