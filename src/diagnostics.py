"""Did crashes fall because of the humps, or were they falling already?

Event study around the install month. Every treated window is compared with the average
control block in the SAME calendar months, so city-wide trends and COVID cancel out.
Confidence intervals: bootstrap over blocks (treated and control resampled).
"""
import json
import numpy as np
import pandas as pd
from config import GOLD, REPORTS, N_MONTHS

B = 1000
rng = np.random.default_rng(20261223)
WIN = {-3: (-36, -24), -2: (-24, -12), -1: (-12, 0), 0: (1, 13), 1: (13, 25), 2: (25, 37)}
PRE3, PRE1, PREA, POST = (-36, 0), (-12, 0), (-36, -12), (1, 37)

def z(event, a, b):
    e = event.to_numpy(int)[:, None]; m = np.arange(N_MONTHS)[None, :]
    return ((m >= e + a) & (m < e + b)).astype(np.float32)

def weights(n):
    w = rng.multinomial(n, np.full(n, 1 / n), size=B).astype(np.float32)
    return np.vstack([np.ones(n, np.float32), w])          # row 0 = point estimate

def ratios(Y, T, C, event, windows):
    """treated / expected for each window; shape (B+1, windows)."""
    wt, wc = weights(len(T)), weights(len(C))
    c = (wc @ Y[C]) / len(C)
    out = []
    for a, b in windows:
        Z = z(event, a, b)
        out.append((wt @ (Y[T] * Z).sum(1)) / ((wt @ Z) * c).sum(1))
    return np.stack(out, 1)

def ci(x):
    lo, hi = np.percentile(x[1:], [2.5, 97.5]); return [round(float(v), 4) for v in (x[0], lo, hi)]

def main():
    b = pd.read_parquet(GOLD / "blocks.parquet"); P = np.load(GOLD / "panel.npz")
    G = {g: np.flatnonzero(b.group.eq(g)) for g in b.group.unique()}
    def sample(ev):
        return ev.ge(36) & ev.le(N_MONTHS - 37)
    t = np.flatnonzero((b.group.eq("hump") & sample(b.install_m)).fillna(False))
    res = {"n_treated": len(t), "controls": {k: len(v) for k, v in G.items()}}
    ctr = {"feasible_declined": G["feasible_declined"], "denied_slow": G["denied_slow"],
           "denied_geometry": G["denied_geometry"], "project_block": G["project_block"]}
    res["treated_counts"] = {k: [float((P[k][t] * z(b.install_m.iloc[t], *w)).sum()) for w in WIN.values()] for k in P.files}
    for y in P.files:
        for k, C in ctr.items():
            r = ratios(P[y], t, C, b.install_m.iloc[t], list(WIN.values()) + [PRE3, PRE1, PREA, POST])
            res[f"{y}|{k}"] = {"event": [ci(r[:, i]) for i in range(6)],
                "vs_pre3": ci(r[:, 9] / r[:, 6] - 1), "vs_pre1": ci(r[:, 9] / r[:, 7] - 1),
                "vs_pre_y3y2": ci(r[:, 9] / r[:, 8] - 1), "predrop_y1_vs_y3y2": ci(r[:, 7] / r[:, 8] - 1)}
    # Is the early drop caused by pedestrian-signal changes at the corners?
    lp = b.lpi_m.iloc[t].to_numpy(); e = b.install_m.iloc[t].to_numpy(float)
    keep = t[~((lp >= e - 36) & (lp < e + 37))]
    Cn = ctr["denied_slow"][b.lpi_m.iloc[ctr["denied_slow"]].isna()]
    r = ratios(P["all"], keep, Cn, b.install_m.iloc[keep], [PRE3, PRE1, PREA, POST])
    res["no_lpi"] = {"n": len(keep), "vs_pre3": ci(r[:, 3] / r[:, 0] - 1), "vs_pre1": ci(r[:, 3] / r[:, 1] - 1),
                     "predrop": ci(r[:, 1] / r[:, 2] - 1)}
    # Align on the request instead: is there a spike that triggers the request?
    for g, col in (("hump", "request_m"), ("feasible_declined", "first_request_m"), ("denied_slow", "first_request_m")):
        i = np.flatnonzero((b.group.eq(g) & sample(b[col])).fillna(False))
        r = ratios(P["all"], i, G["denied_geometry"], b[col].iloc[i], list(WIN.values()))
        res[f"request|{g}"] = {"n": len(i), "event": [ci(r[:, k]) for k in range(6)]}
    lag = (b.install_m - b.request_m).iloc[t].astype(float)
    res["lag_months"] = lag.quantile([.25, .5, .75]).tolist()
    # placebo: pretend install happened 24 months earlier, only pre-install data used
    ev = b.install_m.iloc[t] - 24; ok = ev.ge(24).to_numpy(bool); 
    r = ratios(P["all"], t[ok], ctr["denied_slow"], ev[ok], [(-24, 0), (1, 24)])
    res["placebo_24m"] = {"n": int(ok.sum()), "effect": ci(r[:, 1] / r[:, 0] - 1)}
    (REPORTS / "diagnostics.json").write_text(json.dumps(res, indent=1))
    print("n", len(t), "lag", res["lag_months"], "\ncounts", res["treated_counts"])
    for k, v in res.items():
        if "|" in k or k in ("no_lpi", "placebo_24m"): print(k, json.dumps(v))

if __name__ == "__main__":
    main()
