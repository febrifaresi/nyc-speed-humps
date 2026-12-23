"""Clean the three feeds and give every street block one status.

The key rule: `installationdate` belongs to the PROJECT, not to the block. One project
often covers several blocks and only the ones marked Feasible, with at least one proposed
hump and no cancelled sign order, received a hump.
"""
import numpy as np
import pandas as pd
from config import BRONZE, SILVER, KX, KY, LAT0, LON0, MIN_LEN, MAX_LEN, START

SLOW = "BELOW criteria"
GEOMETRY = ("driveways", "too short", "utilities", "curve", "too wide", "stop controls")
CANCEL = "CANCEL|NO INSTALL|NOT RECOMM"

def month_index(s):
    p = pd.Period(START, "M")
    d = pd.to_datetime(s, errors="coerce")
    return ((d.dt.year - p.year) * 12 + d.dt.month - p.month).astype("Int64")

def xy(lat, lon):
    return (lon.astype(float) - LON0) * KX, (lat.astype(float) - LAT0) * KY

def street(s):
    return s.str.upper().str.replace(r"\s+", " ", regex=True).str.strip()

def requests():
    h = pd.read_parquet(BRONZE / "speed_humps.parquet").drop_duplicates().copy()
    for c in ("request", "installation", "closed", "markings"):
        h[c + "_m"] = month_index(h[c + "date"])
    h["feasible"] = h.segmentstatusdescription.eq("Feasible")
    h["n_humps"] = pd.to_numeric(h.numsrproposed, errors="coerce")
    signs = h[["newsign1", "newsign2", "oldsign1", "oldsign2"]].fillna("").agg(" ".join, axis=1)
    h["cancelled"] = signs.str.upper().str.contains(CANCEL)
    h["got_hump"] = h.installation_m.notna() & h.feasible & h.n_humps.ge(1) & ~h.cancelled
    h["project_block"] = h.installation_m.notna() & ~h.feasible        # sister block, no hump
    h["unclear"] = h.installation_m.notna() & h.feasible & ~h.got_hump
    r = h.denialreason.fillna("")
    h["denied_slow"] = r.str.contains(SLOW, regex=False)
    h["denied_geometry"] = r.apply(lambda t: any(g in t for g in GEOMETRY))
    h["feasible_declined"] = h.feasible & h.installation_m.isna() & h.projectstatus.str.contains(
        "Reject planning proposal of Feasible|Study Canceled|Reducer denied", na=False)
    h["on_street"] = street(h.onstreet)
    return h

def blocks(h):
    h = h.sort_values(["segmentid", "request_m"])
    first = h.groupby("segmentid").first()
    b = first[["on_street", "geoboroughname", "trafficdirection"]].copy()
    b["x1"], b["y1"] = xy(first.fromlatitude, first.fromlongitude)
    b["x2"], b["y2"] = xy(first.tolatitude, first.tolongitude)
    b["length_m"] = np.hypot(b.x2 - b.x1, b.y2 - b.y1)
    inst = h[h.got_hump]
    b["install_m"] = inst.groupby("segmentid").installation_m.min()
    b["n_humps"] = inst.sort_values("installation_m").groupby("segmentid").n_humps.first()
    b["cushion"] = inst.groupby("segmentid").speedcushion.first().eq("Yes")
    b["request_m"] = inst.groupby("segmentid").request_m.min()
    b["first_request_m"] = h.groupby("segmentid").request_m.min()
    for c in ("project_block", "unclear", "denied_slow", "denied_geometry", "feasible_declined"):
        b[c] = h.groupby("segmentid")[c].any()
    b["group"] = np.select(
        [b.unclear & b.install_m.isna(), b.install_m.notna(), b.project_block, b.feasible_declined,
         b.denied_slow, b.denied_geometry],
        ["unclear", "hump", "project_block", "feasible_declined", "denied_slow", "denied_geometry"], "other")
    b["usable"] = b.length_m.between(MIN_LEN, MAX_LEN)
    return b.reset_index()

def crashes():
    c = pd.read_parquet(BRONZE / "crashes_injury.parquet")
    o = pd.DataFrame({"collision_id": c.collision_id, "m": month_index(c.crash_date)})
    o["lat"], o["lon"] = c.latitude.astype(float), c.longitude.astype(float)
    ok = o.lat.between(40.45, 40.95) & o.lon.between(-74.3, -73.65)
    o["located"] = ok
    o["x"], o["y"] = xy(o.lat, o.lon)
    for k, v in {"injured": "number_of_persons_injured", "killed": "number_of_persons_killed",
                 "ped": "number_of_pedestrians_injured", "cyc": "number_of_cyclist_injured"}.items():
        o[k] = pd.to_numeric(c[v]).fillna(0).astype(int)
    o["on_street"], o["cross_street"] = street(c.on_street_name), street(c.cross_street_name)
    o["has_address"] = c.off_street_name.notna()
    return o

def lpi():
    l = pd.read_parquet(BRONZE / "lpi_signals.parquet")
    o = pd.DataFrame({"lpi_m": month_index(l.install_da)})
    o["x"], o["y"] = xy(l.lat, l.long)
    return o.dropna()

def main():
    h = requests(); b = blocks(h); c = crashes(); l = lpi()
    h.to_parquet(SILVER / "requests.parquet"); b.to_parquet(SILVER / "blocks.parquet")
    c.to_parquet(SILVER / "crashes.parquet"); l.to_parquet(SILVER / "lpi.parquet")
    print(b[b.usable].group.value_counts().to_string())
    print(f"crashes {len(c):,}, located {c.located.mean():.1%}")

if __name__ == "__main__":
    main()
