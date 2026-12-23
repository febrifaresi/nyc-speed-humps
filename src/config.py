"""Paths and constants shared by every stage."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW, BRONZE, SILVER, GOLD = (ROOT / "data" / d for d in ("raw", "bronze", "silver", "gold"))
REPORTS = ROOT / "reports"
for d in (BRONZE, SILVER, GOLD, REPORTS):
    d.mkdir(parents=True, exist_ok=True)
# Month index 0 = July 2012 (first month of the crash feed). Last full month = November 2026.
START = "2012-07"
END = "2026-11"
N_MONTHS = 173
# Local metric projection around New York City (metres per degree at 40.7 N)
LAT0, LON0 = 40.7, -73.95
KX, KY = 84_394.0, 111_050.0
NEAR_M = 20.0        # a crash belongs to a block if it is within 20 m of its centre line
CORNER_M = 12.0      # crashes closer than this to a block end are corner crashes
MIN_LEN, MAX_LEN = 40.0, 600.0
