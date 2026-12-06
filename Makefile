PY=PYTHONPATH=src .venv/bin/python

.PHONY: setup test

setup:
	uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt

test:
	$(PY) -m pytest -q
