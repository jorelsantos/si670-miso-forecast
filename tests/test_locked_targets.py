"""The locked JSON must match the targets text in docs/DECISIONS.md."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_locked_json_matches_decisions():
    locked = json.loads((ROOT / "docs" / "locked_targets.json").read_text())
    text = (ROOT / "docs" / "DECISIONS.md").read_text()
    assert f"= {locked['B_mape_pct']:.3f}%" in text
    for f in ["S1_must_factor", "S1_floor_factor", "S1plus_factor"]:
        assert f"{locked[f]:.2f} x B" in text
