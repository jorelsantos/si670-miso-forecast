PY=PYTHONPATH=src .venv/bin/python

.PHONY: setup test

setup:
	uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt

test:
	$(PY) -m pytest -q

.PHONY: baselines
baselines:
	$(PY) run/10_baselines.py

.PHONY: cv-default cv-tuned
cv-default:
	$(PY) run/20_cv.py --model ridge --grid default
	$(PY) run/20_cv.py --model hgb --grid default
	$(PY) run/20_cv.py --model knn --grid default

cv-tuned:
	$(PY) run/20_cv.py --model ridge --grid tuned
	$(PY) run/20_cv.py --model hgb --grid tuned
	$(PY) run/20_cv.py --model knn --grid tuned

.PHONY: cv-summary
cv-summary:
	$(PY) run/21_cv_summary.py

.PHONY: final
final:
	$(PY) run/30_final.py

.PHONY: score
score:
	$(PY) run/32_score.py

.PHONY: strict
strict:
	$(PY) run/31_strict.py

.PHONY: drift
drift:
	$(PY) run/40_drift.py

.PHONY: drift-facts
drift-facts:
	$(PY) run/43_drift_facts.py

.PHONY: slices
slices:
	$(PY) run/41_slices.py

.PHONY: stress2026
stress2026:
	$(PY) run/42_stress2026.py

.PHONY: figures figures-poster poster
figures:
	$(PY) run/50_figures.py

figures-poster:
	$(PY) run/52_poster_figures.py

poster:
	$(PY) reports/poster/build_poster.py
	soffice --headless --convert-to pdf --outdir reports/poster reports/poster/poster.pptx

.PHONY: peak-window
peak-window:
	$(PY) run/51_peak_window.py
