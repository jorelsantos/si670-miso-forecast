"""The poster copy deck is complete, short enough for a poster, keeps the
drift wording, and uses only numbers that trace to a tested sheet."""
import re
from pathlib import Path

import pytest

from test_outline_numbers import SPEC, _line

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "reports/poster/poster_text.md"
DTE = ROOT / "reports/poster/dte_corner_facts.md"

REQUIRED = ["TITLE", "SUBTITLE", "AUTHOR", "AFFILIATION", "HERO", "PROBLEM", "WHY_IT_MATTERS",
            "DATA", "METHOD", "RESULTS", "LIMITS", "DRIFT", "DTE_CORNER", "CONCLUSIONS",
            "CHART_fig1", "CHART_fig2", "CHART_fig3", "CHART_fig4",
            "QR_CAPTION", "REFERENCES_SHORT"]
NOT_COUNTED = {"TITLE", "REFERENCES_SHORT", "AFFILIATION"}
NO_NUMBER_CHECK = {"REFERENCES_SHORT", "AFFILIATION", "TITLE"}
# Plain counts and units that are design facts, not results (hours, window ends, interval level).
ALLOWED_INTS = {1, 3, 5, 7, 10, 24, 95}
DRIFT_PHRASE = "consistent with an upward load shift; weather and other loads not ruled out"
NUM = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?")


def sections():
    out, key = {}, None
    for line in TEXT.read_text().splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = []
        elif key and line.strip() and not line.startswith("<!--"):
            out[key].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def sheet_numbers():
    box = "\n".join(_line(*s) for s in SPEC) + "\n" + DTE.read_text()
    return [float(t.replace(",", "").lstrip("+-")) for t in NUM.findall(box)]


def test_all_sections_present():
    s = sections()
    missing = [k for k in REQUIRED if not s.get(k)]
    assert not missing, missing
    assert 1 <= len(s["TITLE"].splitlines()) <= 2, "title is one string on at most 2 lines"


def test_six_hero_cards():
    rows = [r for r in sections()["HERO"].splitlines() if r.startswith("- H")]
    assert len(rows) == 6 and all(r.count("|") == 3 for r in rows)


def test_word_budget():
    s = sections()
    words = sum(len(v.split()) for k, v in s.items() if k not in NOT_COUNTED)
    assert 500 <= words <= 850, words


def test_drift_wording():
    assert DRIFT_PHRASE in sections()["DRIFT"]
    assert "proves" not in TEXT.read_text().lower()


def test_no_em_dashes():
    assert "\u2014" not in TEXT.read_text()


def test_every_number_traces_to_a_sheet():
    known = sheet_numbers()
    bad = []
    for k, v in sections().items():
        if k in NO_NUMBER_CHECK:
            continue
        for tok in NUM.findall(re.sub(r"^\s*-?\s*H\d\b|^\d\. ", "", v, flags=re.M)):
            raw = tok.replace(",", "").lstrip("+-")
            val = float(raw)
            dp = len(raw.split(".")[1]) if "." in raw else 0
            if dp == 0 and val in ALLOWED_INTS:
                continue
            if 2021 <= val <= 2026 and dp == 0:
                continue
            if not any(round(x, dp) == val for x in known):
                bad.append(f"{k}: {tok}")
    assert not bad, bad


def test_markup_is_balanced():
    text = TEXT.read_text()
    assert text.count("**") % 2 == 0
    assert len(re.findall(r"\{(me|miso)\|", text)) == len(re.findall(r"\{(?:me|miso)\|[^{}]*\}", text))


def test_color_keys_match_series():
    from miso import poster_style

    assert poster_style.SERIES["hgb"] == poster_style.PALETTE["blue"]
    assert poster_style.SERIES["eia_df"] == poster_style.PALETTE["maize_dark"]
    for m in ("baseline_24", "baseline_168", "ridge", "knn"):
        assert poster_style.SERIES[m] == poster_style.PALETTE["gray_series"], m
