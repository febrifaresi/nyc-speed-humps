"""Builds and runs the three notebooks from the pipeline outputs."""
import nbformat as nbf
from nbclient import NotebookClient
from config import ROOT
M, K = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
SETUP = '''import sys, json
from pathlib import Path
ROOT = Path.cwd().parent; sys.path.insert(0, str(ROOT / "src"))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image
from config import SILVER, GOLD, REPORTS, N_MONTHS
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})'''
NB = {"01_data_and_trap": [
 M("# 1. The data, and the trap in it\nThree public files from NYC Open Data are cleaned and joined on the map. One field is easy to misread."), K(SETUP),
 K('q = pd.read_parquet(SILVER / "requests.parquet"); b = pd.read_parquet(SILVER / "blocks.parquet"); c = pd.read_parquet(SILVER / "crashes.parquet")\nprint(f"{len(q):,} request rows after removing exact duplicates, {len(b):,} blocks, {len(c):,} injury crashes, {c.located.mean():.1%} located")'),
 M("## The install date belongs to the project\nA project often covers several blocks. Only blocks marked *Feasible* can have a hump."),
 K('d = q[q.installation_m.notna()]; print(d.segmentstatusdescription.value_counts()); d[d.segmentstatusdescription.eq("Not Feasible")].denialreason.value_counts().head(5)'),
 M("More than half of the dated rows did not get a hump. The next cell shows one project where a single block did."),
 K('p = d.groupby("projectcode").feasible.agg(["size", "sum"]); code = p[(p["size"] == 4) & (p["sum"] == 1)].index[0]\nd[d.projectcode == code][["on_street", "fromstreet", "tostreet", "segmentstatusdescription", "n_humps", "installationdate", "denialreason"]]'),
 M("## Final groups"), K('b[b.usable].group.value_counts().to_frame("blocks")'),
 M("## Where crashes are recorded\nMost sit at corners. Mid-block crashes are too rare to analyse alone."),
 K('l = pd.read_parquet(GOLD / "crash_block.parquet"); print(f"{l.mid.mean():.1%} of block-crash links are mid-block")\ny = c.assign(year=2012 + (c.m.astype(int) + 6) // 12).groupby("year").size(); ax = y.loc[2013:2025].plot.bar(color="#2b62ad", figsize=(8, 3)); ax.set_title("Injury crashes per year", loc="left"); plt.show()')],
"02_effect": [
 M("# 2. Did humps reduce injury crashes?\nEach hump block is compared with five nearby blocks of the same borough, traffic direction and similar length that asked for a hump and did not have one in the window. The rules were set before looking at the results."), K(SETUP),
 K('E = json.loads((REPORTS / "effect.json").read_text()); pct = lambda t: f"{100*t[0]:+.1f}% ({100*t[1]:+.1f} to {100*t[2]:+.1f})"\nprint("All injury crashes      ", pct(E["main|all"])); print("Pedestrian hurt         ", pct(E["main|ped"])); print("Avoided per 100 blocks/yr", [round(v, 1) for v in E["avoided_per_100_blocks_per_year"]])'),
 M("## The same number by hand\nThe estimate is a ratio of ratios: (after / before) on hump blocks, divided by (after / before) on their controls."),
 K('P = np.load(GOLD / "panel.npz")["all"]; Q = np.load(GOLD / "pairs_main.npy"); s = np.zeros(4)\nfor i, j, m in Q:\n    s += [P[i, m-36:m].sum(), P[i, m+1:m+37].sum(), P[j, m-36:m].sum(), P[j, m+1:m+37].sum()]\nprint(f"hump blocks x{s[1]/s[0]:.3f}, controls x{s[3]/s[2]:.3f}, effect {(s[1]/s[0])/(s[3]/s[2])-1:+.1%}")'),
 M("## Year by year"), K('Image(str(REPORTS / "figures/event_study.png"), width=850)'),
 M("## Checks\nThe grey rows should be near zero. The last grey row belongs to a method that failed and was dropped."), K('Image(str(REPORTS / "figures/robustness.png"), width=800)'),
 M("## Why matching on past crashes failed\nIt gave a larger effect, but it also found one two years before any hump. Blocks picked for a low count tend to rebound, and the rebound looks like a benefit of the hump."),
 K('pd.DataFrame({"real date": [pct(E["main|all"]), pct(E["history|all"])], "fake date, 2 years early": [pct(E["placebo"]["main|all"]), pct(E["placebo"]["history|all"])]}, index=["match on place (kept)", "match on past crashes (rejected)"])'),
 M("## Where it works better (exploratory)"), K('Image(str(REPORTS / "figures/subgroups.png"), width=800)')],
"03_priority": [
 M("# 3. Which blocks should come first?\nThe ranking is tested by standing in the past: choose blocks with what was known then, and count what happened next."), K(SETUP),
 K('R = json.loads((REPORTS / "priority.json").read_text())\npd.concat({k: pd.DataFrame(v["rules"]).T.round(0).astype(int) for k, v in R["backtest"].items()}, axis=1)'),
 M("Counting crashes in the last three years does as well as a Poisson regression or gradient boosting, and about four times as well as taking the oldest request first. The simple rule sets the order. The regression only turns counts into an expected future number."),
 K('for k, v in R["backtest"].items():\n    print(k, "regression vs simple count at 300 blocks:", f"{v[\'poisson_vs_simple_300\'][0]:+.1%}", "| predicted / observed:", round(v["calibration"]["Poisson regression"][0] / v["calibration"]["Poisson regression"][1], 2))'),
 M("The regression predicted about 11% too many crashes in both tests, so its forecasts are scaled down by the latest miss."),
 M("## What reordering is worth"), K('q = R["queue_200"]; pd.DataFrame({n: q[k]["avoided_per_year"] for n, k in (("next 200 by crashes", "by_crashes"), ("next 200 by request date", "by_age"))}, index=["estimate", "low", "high"]).T.round(1)'),
 M("## The list"), K('o = pd.read_parquet(GOLD / "priority.parquet"); print(R["candidates"]); o[o.in_queue & ~o.beyond_study][["on_street", "fromstreet", "tostreet", "geoboroughname", "past3", "expected_yr"]].head(10)')]}
def main():
    for n, cells in NB.items():
        nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
        for i, c in enumerate(nb.cells): c["id"] = f"c{i}"
        NotebookClient(nb, timeout=300, resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute(); nbf.write(nb, ROOT / "notebooks" / f"{n}.ipynb"); print(n, "ok")
if __name__ == "__main__": main()
