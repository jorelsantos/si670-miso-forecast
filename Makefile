PY=PYTHONPATH=src .venv/bin/python

.PHONY: setup test

setup:
	uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt

test:
	$(PY) -m pytest -q

.PHONY: baselines
baselines:
	$(PY) run/10_baselines.py
