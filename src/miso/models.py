"""Three model families on the same feature frame.

- ridge: linear. One-hot hour, day of week, month; hour x HDD and hour x CDD
  interactions (the U-shaped temperature effect); scaled numeric features.
- hgb: HistGradientBoostingRegressor, tree-based. early_stopping=False because
  the built-in early stopping uses a random (not time-ordered) split.
- knn: KNeighborsRegressor, instance-based, on scaled numeric features plus
  sin/cos of hour and day of week.

Column roles are found by name, so the same code works for both forecast
origins (day_start and strict_10am).
"""
import re

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

SEED = 670
CAT_COLS = ["hour_ct", "dow", "month"]
BIN_COLS = ["is_weekend", "is_holiday"]

DEFAULT_PARAMS = {
    "ridge": {"alpha": 1.0},
    "hgb": {"learning_rate": 0.1, "max_leaf_nodes": 31, "max_iter": 100, "l2_regularization": 0.0},
    "knn": {"n_neighbors": 5, "weights": "uniform"},
}


def numeric_cols(columns) -> list:
    return [c for c in columns if c not in CAT_COLS + BIN_COLS]


def _daily_degree_cols(columns):
    hdd = [c for c in columns if re.fullmatch(r"hdd_prev2?", c)]
    cdd = [c for c in columns if re.fullmatch(r"cdd_prev2?", c)]
    if len(hdd) != 1 or len(cdd) != 1:
        raise ValueError("expected one daily HDD and one daily CDD column")
    return hdd[0], cdd[0]


def _hour_interactions(df: pd.DataFrame) -> np.ndarray:
    """Columns: [hour, hdd, cdd] -> 48 columns (hour == h) * hdd, (hour == h) * cdd."""
    a = np.asarray(df, dtype=float)
    hour, hdd, cdd = a[:, 0].astype(int), a[:, 1], a[:, 2]
    onehot = (hour[:, None] == np.arange(24)[None, :]).astype(float)
    return np.hstack([onehot * hdd[:, None], onehot * cdd[:, None]])


def _cyclic(df: pd.DataFrame) -> np.ndarray:
    """Columns: [hour, dow] -> sin/cos of each."""
    a = np.asarray(df, dtype=float)
    h, d = a[:, 0], a[:, 1]
    return np.column_stack(
        [np.sin(2 * np.pi * h / 24), np.cos(2 * np.pi * h / 24), np.sin(2 * np.pi * d / 7), np.cos(2 * np.pi * d / 7)]
    )


def _ridge(columns, alpha):
    hdd, cdd = _daily_degree_cols(columns)
    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
            ("bin", "passthrough", BIN_COLS),
            ("num", StandardScaler(), numeric_cols(columns)),
            (
                "hour_x_degree",
                make_pipeline(FunctionTransformer(_hour_interactions), StandardScaler()),
                ["hour_ct", hdd, cdd],
            ),
        ]
    )
    return Pipeline([("pre", pre), ("model", Ridge(alpha=alpha))])


def _hgb(**params):
    return HistGradientBoostingRegressor(
        categorical_features=CAT_COLS,
        early_stopping=False,
        random_state=SEED,
        **params,
    )


def _knn(columns, **params):
    hdd, cdd = _daily_degree_cols(columns)
    num = [c for c in numeric_cols(columns) if re.match(r"(demand_|temp_sys_lag|temp_prev2?_mean$)", c)] + [hdd, cdd]
    pre = ColumnTransformer(
        [
            ("num", "passthrough", num),
            ("cyc", FunctionTransformer(_cyclic), ["hour_ct", "dow"]),
            ("hol", "passthrough", ["is_holiday"]),
        ]
    )
    return Pipeline([("pre", pre), ("scale", StandardScaler()), ("model", KNeighborsRegressor(**params))])


def get_model(name: str, columns, **params):
    """Return an unfitted estimator for `name` in {'ridge', 'hgb', 'knn'}."""
    if name not in DEFAULT_PARAMS:
        raise ValueError(f"unknown model {name!r}")
    p = {**DEFAULT_PARAMS[name], **params}
    if name == "ridge":
        return _ridge(list(columns), p["alpha"])
    if name == "hgb":
        return _hgb(**p)
    if name == "knn":
        return _knn(list(columns), **p)
