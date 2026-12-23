"""Which feasible blocks without a hump should come first?

Backtest: stand at an origin month, rank the blocks that were feasible and still had no hump,
then count the injury crashes that really happened there in the next 3 years. Models are trained
only on an earlier origin, whose 3-year outcome was complete before the test origin.
"""
import json
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from config import GOLD, SILVER, REPORTS, N_MONTHS
from effect_model import load, count

H = 36
NOW = N_MONTHS                       # first month after the data (Dec 2026)
ORIGINS = [(NOW - 3 * H, NOW - 2 * H), (NOW - 2 * H, NOW - H)]   # (train origin, test origin)
SIZES = (100, 300, 500)

def features(b, cum, o, crash):
    i = np.arange(len(b)); at = np.full(len(b), o)
    f = pd.DataFrame({f"y{k}": count(cum["all"], i, at, (-12 * k, -12 * (k - 1))) for k in (1, 2, 3)})
    f["past3"] = f.y1 + f.y2 + f.y3
    f["ped3"] = count(cum["ped"], i, at, (-36, 0))
    c = crash[crash.m.between(o - 36, o - 1)]
    near = cKDTree(c[["x", "y"]].to_numpy(float)).query_ball_point(b[["cx", "cy"]].to_numpy(float), 300, return_length=True)
    f["around3"] = np.maximum(near - f.past3, 0)
    f["log_length"] = np.log(b.length_m.to_numpy(float)); f["oneway"] = b.oneway.to_numpy(int)
    f["lpi"] = (b.lpi_m.to_numpy(float) < o).astype(int)
    for g in ("Bronx", "Brooklyn", "Manhattan", "Queens"): f[g] = b.geoboroughname.eq(g).to_numpy(int)
    g = f.copy()
    for k in ("y1", "y2", "y3", "past3", "ped3", "around3"): g[k] = np.log1p(g[k])
    return f, g

def fit(b, cum, crash, o):
    f, g = features(b, cum, o, crash); y = count(cum["all"], np.arange(len(b)), np.full(len(b), o), (0, H))
    s = ~(b.inst.to_numpy() < o + H)                              # no hump up to the end of the window
    glm = make_pipeline(StandardScaler(), PoissonRegressor(alpha=1e-3, max_iter=500)).fit(g[s], y[s])
    gbm = HistGradientBoostingRegressor(loss="poisson", learning_rate=.05, max_iter=200, max_leaf_nodes=15,
                                        min_samples_leaf=100, random_state=0).fit(f[s], y[s])
    return glm, gbm

def unique_crashes(links, blocks, a, z):
    """Crashes near any of these blocks; a corner shared by two of them counts once."""
    return int(links[links.block.isin(blocks) & (links.m >= a) & (links.m < z)].crash.nunique())

def main():
    b, cum = load(); R = {}; links = pd.read_parquet(GOLD / "crash_block.parquet", columns=["block", "crash", "m"])
    crash = pd.read_parquet(SILVER / "crashes.parquet"); crash = crash[crash.located]
    q = pd.read_parquet(SILVER / "requests.parquet"); q = q[q.feasible & ~q.cancelled]
    b["feasible_since"] = b.segmentid.map(q.groupby("segmentid").request_m.min()).astype(float)
    # latest status of the feasible request, to separate the live queue from closed cases
    last = q.sort_values("request_m").groupby("segmentid").projectstatus.last()
    b["status"] = b.segmentid.map(last)
    b["in_queue"] = b.status.fillna("").str.contains("queue|Accept planning proposal of Feasible|Signs ordered|on-hold", regex=True)
    rng = np.random.default_rng(7); bt = {}
    for tr, te in ORIGINS:
        glm, gbm = fit(b, cum, crash, tr); f, g = features(b, cum, te, crash)
        s = np.flatnonzero((b.feasible_since < te).to_numpy() & ~(b.inst.to_numpy() < te + H))
        y = count(cum["all"], s, np.full(len(s), te), (0, H))
        tie = rng.random(len(s)) * 1e-6
        score = {"oldest request first": -b.feasible_since.to_numpy()[s] + tie, "most crashes in last 3 years": f.past3.to_numpy()[s] + tie,
                 "Poisson regression": glm.predict(g.iloc[s]), "gradient boosting": gbm.predict(f.iloc[s])}
        out = {"n_candidates": len(s), "crashes": float(y.sum()), "rules": {}}
        order = {k: np.argsort(-v) for k, v in score.items()}; W = rng.multinomial(len(s), np.full(len(s), 1 / len(s)), size=500)
        for k, v in score.items(): out["rules"][k] = {str(n): unique_crashes(links, s[order[k][:n]], te, te + H) for n in SIZES}
        out["rules"]["random order"] = {str(n): float(np.mean([unique_crashes(links, rng.choice(s, n, replace=False), te, te + H) for _ in range(20)])) for n in SIZES}
        out["crashes_unique"] = unique_crashes(links, s, te, te + H)
        out["calibration"] = {k: [float(score[k].sum()), float(y.sum())] for k in ("Poisson regression", "gradient boosting")}
        # paired bootstrap: regression vs simple rule at n = 300
        d = []
        for w in W:
            idx = np.repeat(np.arange(len(s)), w); top = lambda v: y[idx[np.argsort(-v[idx], kind="stable")[:300]]].sum()
            d.append(top(score["Poisson regression"]) / top(score["most crashes in last 3 years"]) - 1)
        out["poisson_vs_simple_300"] = [out["rules"]["Poisson regression"]["300"] / out["rules"]["most crashes in last 3 years"]["300"] - 1, *np.percentile(d, [2.5, 97.5]).tolist()]
        bt[str(pd.Period("2012-07", "M") + te)] = out
    R["backtest"] = bt
    glm, gbm = fit(b, cum, crash, NOW - H); f, g = features(b, cum, NOW, crash)
    s = np.flatnonzero(b.feasible_since.notna().to_numpy() & b.inst.isna().to_numpy() & ~b.group.isin(["unclear"]).to_numpy())
    o = b.iloc[s][["segmentid", "on_street", "geoboroughname", "length_m", "in_queue", "status", "feasible_since", "cx", "cy", "x1", "y1", "x2", "y2", "hump_dist"]].copy()
    fr = q.sort_values("request_m").groupby("segmentid")[["fromstreet", "tostreet"]].last()
    for c in fr: o[c] = o.segmentid.map(fr[c]).str.replace(r"\s+", " ", regex=True)
    o["past3"] = f.past3.to_numpy()[s].astype(int); o["ped3"] = f.ped3.to_numpy()[s].astype(int)
    # The simple rule matched both models in the backtest, so it sets the ORDER. The regression only
    # turns past counts into an expected future count, scaled by its miss in the latest backtest.
    p_, a_ = bt[str(pd.Period("2012-07", "M") + NOW - H)]["calibration"]["Poisson regression"]; R["calibration_factor"] = a_ / p_
    o["expected_yr"] = glm.predict(g.iloc[s]) * a_ / p_ / 3
    EF = json.loads((REPORTS / "effect.json").read_text()); E = EF["main|all"]; cut = EF["cuts"]["median_length"]
    # Range check: were blocks this busy ever treated in the study sample?
    tr = np.flatnonzero((b.group.eq("hump") & b.inst.between(36, N_MONTHS - 37)).to_numpy())
    lim = float(np.quantile(count(cum["all"], tr, b.inst.to_numpy()[tr].astype(int), (-36, 0)), .99)); R["busy_limit"] = lim
    o["beyond_study"] = (o.past3 > lim) | o.on_street.str.contains("PARKWAY|EXPRESSWAY|HIGHWAY")
    for n, v in zip(("avoided_yr", "avoided_yr_low", "avoided_yr_high"), (E[0], E[2], E[1])): o[n] = -v * o.expected_yr
    hs, hl = EF["heterogeneity"]["short block"]["effect"][0], EF["heterogeneity"]["long block"]["effect"][0]
    o["avoided_by_length"] = -np.where(o.length_m <= cut, hs, hl) * o.expected_yr
    o["block"] = s; o = o.sort_values(["beyond_study", "past3", "expected_yr"], ascending=[True, False, False]).reset_index(drop=True)
    o.insert(0, "rank", o.index + 1); o.to_parquet(GOLD / "priority.parquet")
    def total(d):
        """Yearly crashes avoided if all of d got humps, corners shared by two blocks counted once."""
        k = unique_crashes(links, d.block, NOW - H, NOW) / max(d.past3.sum(), 1)
        return {"n": len(d), "past3_mean": float(d.past3.mean()), "share_unique": k, "in_queue": int(d.in_queue.sum()), "median_length": float(d.length_m.median()),
                "boroughs": d.geoboroughname.value_counts().to_dict(), "avoided_per_year": [float(d[c].sum() * k) for c in ("avoided_yr", "avoided_yr_low", "avoided_yr_high")],
                "avoided_if_effect_depends_on_length": float(d.avoided_by_length.sum() * k)}
    inst = b[b.group.eq("hump")]; yr = 2012 + (inst.inst + 6) // 12
    R["blocks_installed_per_year"] = {str(int(k)): int(v) for k, v in yr.value_counts().sort_index().items() if k >= 2015}
    rec = np.flatnonzero((b.group.eq("hump") & b.inst.between(NOW - 36, NOW - 1)).to_numpy())
    R["recent_installs"] = {"n": len(rec), "past3_mean": float(count(cum["all"], rec, b.inst.to_numpy()[rec].astype(int), (-36, 0)).mean())}
    z = o[~o.beyond_study]; R["candidates"] = {"n": len(o), "in_queue": int(o.in_queue.sum()), "beyond_study": int(o.beyond_study.sum()), "eligible": len(z), "eligible_in_queue": int(z.in_queue.sum())}
    R["top"] = {str(n): total(z[:n]) for n in SIZES}; old = z.sort_values(["feasible_since", "segmentid"]); R["oldest_first"] = {str(n): total(old[:n]) for n in SIZES}
    qz = z[z.in_queue]; m = 200
    R["queue_200"] = {"by_crashes": total(qz[:m]), "by_age": total(qz.sort_values(["feasible_since", "segmentid"])[:m]), "all": total(qz)}
    (REPORTS / "priority.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=1))
    print(o.head(12)[["rank", "on_street", "fromstreet", "tostreet", "geoboroughname", "length_m", "past3", "expected_yr", "in_queue", "status"]].to_string())

if __name__ == "__main__":
    main()
