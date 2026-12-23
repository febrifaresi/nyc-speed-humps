"""Rebuild everything: python run_all.py"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).parent
for s in ("ingest_bronze", "silver", "gold", "diagnostics", "effect_model", "priority", "figures", "export_dashboard_data", "build_notebooks"):
    print(f"== {s}"); subprocess.run([sys.executable, f"{s}.py"], cwd=ROOT / "src", check=True)
subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], cwd=ROOT, check=True)
