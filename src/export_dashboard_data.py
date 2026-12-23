"""Small, public-safe files for the dashboard."""
import shutil
import pandas as pd
from config import GOLD, REPORTS, ROOT, N_MONTHS, KX, KY, LAT0, LON0
OUT = ROOT / "dashboard" / "data"

def main():
    OUT.mkdir(parents=True, exist_ok=True); o = pd.read_parquet(GOLD / "priority.parquet")
    for e in ("1", "2"): o["lon" + e], o["lat" + e] = (o["x" + e] / KX + LON0).round(6), (o["y" + e] / KY + LAT0).round(6)
    p = pd.Period("2012-07", "M"); o["requested"] = [str(p + int(m)) for m in o.feasible_since]
    title = lambda s: s.str.title().str.replace(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m[1] + m[2].lower(), regex=True)
    for c in ("on_street", "fromstreet", "tostreet"): o[c] = title(o[c].fillna(""))
    o["status_group"] = o.in_queue.map({True: "Waiting list", False: "Closed, was feasible"})
    keep = ["segmentid", "on_street", "fromstreet", "tostreet", "geoboroughname", "length_m", "status_group", "status", "requested", "past3", "ped3", "expected_yr", "beyond_study", "lat1", "lon1", "lat2", "lon2", "block"]
    o[keep].round({"length_m": 0, "expected_yr": 4}).to_csv(OUT / "candidates.csv", index=False)
    l = pd.read_parquet(GOLD / "crash_block.parquet", columns=["block", "crash", "m"]); l = l[l.block.isin(o.block) & (l.m >= N_MONTHS - 36)]
    l["crash"] = pd.factorize(l.crash)[0]; l[["block", "crash"]].to_csv(OUT / "crash_links.csv", index=False)   # anonymous ids, to count shared corners once
    for f in ("effect.json", "priority.json"): shutil.copy(REPORTS / f, OUT / f)
    print({f.name: f"{f.stat().st_size/1024:.0f} KB" for f in OUT.iterdir()})

if __name__ == "__main__": main()
