"""Pytest suite for thermodynamic, mass-balance, and limiting-case verification."""

import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.validation import run_validation_checks
from src.system_energy import evaluate_all_systems


def test_all_validation_benchmarks():
    checks = run_validation_checks()
    for c in checks:
        assert c["passed"], f"Failed: {c['test']} -> {c['observed']}"


def test_system_energy_runs_cleanly():
    with open(ROOT / "config/inputs.yaml", "r") as f:
        cfg = yaml.safe_load(f)
    rows = evaluate_all_systems(cfg)
    assert len(rows) == 24  # 6 systems x 4 climates
    for r in rows:
        assert r.total_power_W > 0
        assert r.system_cop > 0
