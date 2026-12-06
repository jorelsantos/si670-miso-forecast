"""Time-based cross-validation on the training years only (decision D7).

3 expanding yearly folds: train 2021 -> validate 2022; train 2021-2022 ->
validate 2023; train 2021-2023 -> validate 2024. Features look only backward,
so no gap is needed. Validation rows match the baseline scoring rows (usable
and EIA forecast present). 2025 rows are never used.
"""
import pandas as pd

from miso.baselines import validation_rows
from miso.metrics import score
from miso.models import get_model

VAL_YEARS = (2022, 2023, 2024)


def folds(meta: pd.DataFrame):
    """Yield (val_year, train_mask, val_mask) over the training years only."""
    val_ok = validation_rows(meta)
    for vy in VAL_YEARS:
        train = meta["usable"] & (meta["year_ct"] < vy) & (meta["year_ct"] >= 2021)
        val = val_ok & (meta["year_ct"] == vy)
        assert not (train & (meta["year_ct"] >= 2025)).any()
        assert not (val & (meta["year_ct"] >= 2025)).any()
        yield vy, train, val


def run_cv(name: str, params: dict, X: pd.DataFrame, y: pd.Series, meta: pd.DataFrame):
    """Return (per-fold score frame, out-of-fold prediction frame)."""
    rows, oof = [], []
    for vy, tr, va in folds(meta):
        model = get_model(name, X.columns, **params)
        model.fit(X[tr], y[tr])
        p = model.predict(X[va])
        rows.append({"fold": vy, **score(y[va], p)})
        oof.append(pd.DataFrame({"timestamp_utc": meta.loc[va, "timestamp_utc"].values, "y": y[va].values, "pred": p, "fold": vy}))
    return pd.DataFrame(rows), pd.concat(oof, ignore_index=True)
