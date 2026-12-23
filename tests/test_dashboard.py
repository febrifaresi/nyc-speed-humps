import json
from pathlib import Path
import pytest
pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest
ROOT = Path(__file__).resolve().parents[1]; APP = str(ROOT / "dashboard" / "app.py")
PAGES = ["The answer", "The evidence", "Where it works", "Who goes first", "Data and method"]

@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page):
    a = AppTest.from_file(APP, default_timeout=60).run(); a.button_group[0].set_value(page).run(); assert not a.exception

def test_planner_matches_report():
    a = AppTest.from_file(APP, default_timeout=60).run(); a.button_group[0].set_value("Who goes first").run()
    q = json.loads((ROOT / "reports/priority.json").read_text())["queue_200"]; t = " ".join(m.value for m in a.markdown)
    assert f'{q["by_crashes"]["avoided_per_year"][0]:.1f} a year' in t and f'{q["by_age"]["avoided_per_year"][0]:.1f} a year' in t
