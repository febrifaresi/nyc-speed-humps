"""Matched difference-in-differences for the effect of a speed hump.

Rules fixed before looking at results
  Main    exact borough + traffic direction; nearest on location and length (5 controls)
  History main + similar crash count in the 3 years before. REJECTED: it fails the placebo test
          (an 8% "effect" two years before any hump). Controls have more crashes on average, so
          those picked for a low count rebound later. Kept only to document the failure.
  Window  3 years before vs 3 years after, install month skipped
  Controls  blocks that asked and got no hump, or got one > 3 years later; at least 150 m
          from any block that got a hump, so spillovers do not contaminate them
  CI      bootstrap of matched sets over 2 km grid cells (neighbours share corners, crashes and
          controls); a set is one treated block with its controls
"""
import json
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import norm
from config import GOLD, SILVER, REPORTS, N_MONTHS

B, K = 2000, 5
YEARS = [(-36, -24), (-24, -12), (-12, 0), (1, 13), (13, 25), (25, 37)]
PRE, POST = (-36, 0), (1, 37)

def load():
    b = pd.read_parquet(GOLD / "blocks.parquet"); P = np.load(GOLD / "panel.npz")
    b["cx"], b["cy"] = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    b["cell"] = pd.factorize((b.cx // 2000).astype(int).astype(str) + "_" + (b.cy // 2000).astype(int).astype(str))[0]
    b["oneway"] = b.trafficdirection.isin(["A", "W"])
    b["inst"] = b.install_m.astype(float)
    h = b[b.group.eq("hump")]
    d, _ = cKDTree(h[["cx", "cy"]]).query(b[["cx", "cy"]].to_numpy(float), k=2)
    b["hump_dist"] = np.where(b.group.eq("hump"), d[:, 1], d[:, 0])
    cum = {k: np.hstack([np.zeros((len(b), 1)), np.cumsum(P[k].astype(float), axis=1)]) for k in P.files}
    return b, cum

def count(cum, i, e, w):
    lo, hi = np.clip(e + w[0], 0, N_MONTHS), np.clip(e + w[1], 0, N_MONTHS)
    return cum[i, hi] - cum[i, lo]

def match(b, cum, t, e, history=False, pool=None, far=150, k=K, late=37, pre=PRE):
    """Return pairs (treated index, control index, event month)."""
    out = []; cxy = b[["cx", "cy"]].to_numpy(float); L = np.log(b.length_m.to_numpy(float)); inst = b.inst.to_numpy()
    never = b.group.isin(["feasible_declined", "denied_slow", "denied_geometry", "other"]).to_numpy() & (b.hump_dist.to_numpy() >= far)
    later = b.group.eq("hump").to_numpy()
    if pool is not None: never = never & pool; later = later & False
    key = (b.geoboroughname + b.oneway.astype(str)).to_numpy()
    for g in np.unique(key[t]):
        cand = np.flatnonzero((key == g) & (never | later))
        for i, m in zip(t[key[t] == g], e[key[t] == g]):
            c = cand[(never[cand]) | (inst[cand] > m + late)]; c = c[c != i]
            d = np.hypot(*(cxy[c] - cxy[i]).T)
            s = (d / 1500) ** 2 + ((L[c] - L[i]) / .25) ** 2
            ok = d > 100
            if history:
                a = np.sqrt(count(cum["all"], np.array([i]), np.array([m]), pre))
                s = s / 4 + ((np.sqrt(count(cum["all"], c, np.full(len(c), m), pre)) - a) / .3) ** 2
            s = np.where(ok, s, np.inf); q = np.argpartition(s, k)[:k]
            out += [(i, j, m) for j in c[q]]
    return np.array(out)

def cell_weights(b, seed=20261223):
    n = b.cell.max() + 1
    w = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=B)
    return np.vstack([np.ones(n), w])[:, b.cell.to_numpy()].astype(np.float32)

def sums(cum, pairs, W, w, sub=None):
    i, j, m = pairs.T
    if sub is not None: r = sub[i]; i, j, m = i[r], j[r], m[r]
    # every treated block appears K times, which rescales both periods equally
    a = W[:, i] @ count(cum, i, m, w)
    c = W[:, i] @ count(cum, j, m, w)
    return a, c

def did(cum, pairs, W, pre=PRE, post=POST, sub=None):
    a0, c0 = sums(cum, pairs, W, pre, sub); a1, c1 = sums(cum, pairs, W, post, sub)
    return (a1 / a0) / (c1 / c0) - 1

def ci(x):
    x = np.asarray(x); lo, hi = np.nanpercentile(x[1:], [2.5, 97.5]); return [round(float(v), 4) for v in (x[0], lo, hi)]

def main():
    b, cum = load(); W = cell_weights(b); R = {}
    ins = b.group.eq("hump") & b.inst.between(36, N_MONTHS - 37)
    t = np.flatnonzero(ins); e = b.inst.to_numpy()[t].astype(int)
    main_p = match(b, cum, t, e); hist_p = match(b, cum, t, e, history=True)
    i, j, m = main_p.T
    R["n"] = {"treated": len(t), "controls_used": int(len(np.unique(j))), "cells": int(b.cell.iloc[t].nunique()),
              "median_distance_m": float(np.median(np.hypot(b.cx.to_numpy()[i] - b.cx.to_numpy()[j], b.cy.to_numpy()[i] - b.cy.to_numpy()[j])))}
    R["balance"] = {}
    for nm, p in (("main", main_p), ("history", hist_p)):
        ii, jj, mm = p.T
        R["balance"][nm] = {"length_m": [float(b.length_m.iloc[ii].mean()), float(b.length_m.iloc[jj].mean())],
            "crashes_pre3": [float(count(cum["all"], ii, mm, PRE).mean()), float(count(cum["all"], jj, mm, PRE).mean())]}
    for y in ("all", "ped", "mid"):
        R[f"main|{y}"] = ci(did(cum[y], main_p, W)); R[f"history|{y}"] = ci(did(cum[y], hist_p, W))
        ev = []
        for w in YEARS:
            a, c = sums(cum[y], main_p, W, w); a0, c0 = sums(cum[y], main_p, W, PRE)
            ev.append(ci((a / a0) / (c / c0) * 36 / 12 / 3 - 1))
        R[f"event|{y}"] = ev
    R["raw_before_after|all"] = ci((lambda a0, a1: a1 / a0 - 1)(sums(cum["all"], main_p, W, PRE)[0], sums(cum["all"], main_p, W, POST)[0]))
    # robustness
    rob = {}
    rob["baseline last year only"] = did(cum["all"], main_p, W, pre=(-12, 0))
    rob["baseline years -3 and -2"] = did(cum["all"], main_p, W, pre=(-36, -12))
    rob["10 controls"] = did(cum["all"], match(b, cum, t, e, k=10), W)
    rob["controls >= 300 m from humps"] = did(cum["all"], match(b, cum, t, e, far=300), W)
    rob["feasible but declined only"] = did(cum["all"], match(b, cum, t, e, pool=b.group.eq("feasible_declined").to_numpy()), W)
    rob["denied, already slow only"] = did(cum["all"], match(b, cum, t, e, pool=b.group.eq("denied_slow").to_numpy()), W)
    lp = b.lpi_m.to_numpy(float)
    ch = lambda k, m: (lp[k] >= m - 36) & (lp[k] < m + 37)
    rob["no signal change (LPI) in window"] = did(cum["all"], main_p[~ch(i, m) & ~ch(j, m)], W)
    yr = 2012 + (m + 6) // 12
    rob["installs 2015-2019"] = did(cum["all"], main_p[yr < 2020], W)
    rob["installs 2020-2023"] = did(cum["all"], main_p[yr >= 2020], W)
    R["robustness"] = {k: ci(v) for k, v in rob.items()}
    # placebo: 24 months earlier, only pre-install data
    ok = e - 24 >= 24; pt, pe = t[ok], e[ok] - 24
    pl = {n: match(b, cum, pt, pe, history=h, late=61, pre=(-24, 0)) for n, h in (("main", False), ("history", True))}
    R["placebo"] = {f"{n}|{y}": ci(did(cum[y], p, W, (-24, 0), (1, 24))) for n, p in pl.items() for y in ("all", "ped")}
    # spillover: never-hump blocks 20-150 m from a new hump, treated as if they were treated
    H = b.iloc[t]; tr = cKDTree(H[["cx", "cy"]].to_numpy(float))
    cand = np.flatnonzero(b.group.isin(["feasible_declined", "denied_slow", "denied_geometry", "other", "project_block"]) & (b.hump_dist < 150))
    d, q = tr.query(b[["cx", "cy"]].to_numpy(float)[cand], distance_upper_bound=150); g = np.isfinite(d)
    sp = match(b, cum, cand[g], e[q[g]]); R["spillover_150m"] = {"n": int(g.sum()), "all": ci(did(cum["all"], sp, W)), "ped": ci(did(cum["ped"], sp, W))}
    # persistence: humps with 6 years of follow-up
    lt = np.flatnonzero(b.group.eq("hump") & b.inst.between(36, N_MONTHS - 73)); lp_ = match(b, cum, lt, b.inst.to_numpy()[lt].astype(int), late=73)
    R["persistence"] = {"n": len(lt), "years_1_3": ci(did(cum["all"], lp_, W)), "years_4_6": ci(did(cum["all"], lp_, W, post=(37, 73)))}
    # heterogeneity (exploratory)
    pre3 = count(cum["all"], t, e, PRE); L = b.length_m.to_numpy(); S = {}
    # Splitting on a block's own past crashes would build in regression to the mean, so use the
    # crashes AROUND it (20-300 m from its centre) in the first 3 years of data.
    c = pd.read_parquet(SILVER / "crashes.parquet"); c = c[c.located & c.m.between(0, 35)]
    ct = cKDTree(c[["x", "y"]].to_numpy(float)); ctr = b[["cx", "cy"]].to_numpy(float)
    near = ct.query_ball_point(ctr, 300, return_length=True) - cum["all"][:, 36]
    lm, nm_ = np.median(L[t]), np.median(near[t])
    S["quiet area"], S["busy area"] = near <= nm_, near > nm_
    S["one-way"], S["two-way"] = b.oneway.to_numpy(), ~b.oneway.to_numpy()
    S["one hump"], S["two or more humps"] = b.n_humps.eq(1).to_numpy(), b.n_humps.ge(2).to_numpy(dtype=bool, na_value=False)
    S["short block"], S["long block"] = L <= lm, L > lm
    for x in ("Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"): S[x] = b.geoboroughname.eq(x).to_numpy()
    R["cuts"] = {"median_area_crashes_3y": float(nm_), "median_length": float(lm)}
    het = {}
    for k, s in S.items():
        het[k] = {"n": int(s[t].sum()), "pre_rate_per_year": round(float(pre3[s[t]].mean() / 3), 3), "effect": ci(did(cum["all"], main_p, W, sub=s))}
    def diff(x, y):
        d = np.log1p(did(cum["all"], main_p, W, sub=S[x])) - np.log1p(did(cum["all"], main_p, W, sub=S[y]))
        return {"log_ratio": ci(d), "p": round(float(2 * norm.sf(abs(d[0]) / np.nanstd(d[1:]))), 4)}
    R["heterogeneity"] = het
    R["het_difference"] = {"busy vs quiet area": diff("busy area", "quiet area"), "two+ vs one hump": diff("two or more humps", "one hump"),
        "one-way vs two-way": diff("one-way", "two-way"), "long vs short block": diff("long block", "short block"),
        "Bronx+Queens vs rest": None}
    S["BQ"] = S["Bronx"] | S["Queens"]; S["rest"] = ~S["BQ"]
    R["het_difference"]["Bronx+Queens vs rest"] = diff("BQ", "rest")
    a, _ = sums(cum["all"], main_p, W, POST); eff = did(cum["all"], main_p, W)
    R["avoided_per_100_blocks_per_year"] = ci((a / (1 + eff) - a) / W[:, i].sum(1) * 100 / 3)
    lk = pd.read_parquet(GOLD / "crash_block.parquet"); lk = lk[lk.block.isin(t)]; em = pd.Series(e, index=t)
    d_ = lk.m - lk.block.map(em); lk = lk[(d_ >= 1) & (d_ < 37)]
    R["links_per_unique_crash_after"] = round(len(lk) / lk.crash.nunique(), 3)
    np.save(GOLD / "pairs_main.npy", main_p); np.save(GOLD / "pairs_history.npy", hist_p)
    (REPORTS / "effect.json").write_text(json.dumps(R, indent=1))
    for k, v in R.items():
        if isinstance(v, dict) and k in ("robustness", "heterogeneity", "placebo", "het_difference"):
            print(k); [print("   ", a, x) for a, x in v.items()]
        else: print(k, v)

if __name__ == "__main__":
    main()
