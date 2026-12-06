"""Error metrics. Callers must drop rows with NaN before calling."""
import numpy as np


def _arrays(y, p):
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    if y.shape != p.shape:
        raise ValueError("y and p must have the same shape")
    if np.isnan(y).any() or np.isnan(p).any():
        raise ValueError("NaN in inputs; drop those rows first")
    return y, p


def mae(y, p) -> float:
    """Mean absolute error, in the units of y (MW)."""
    y, p = _arrays(y, p)
    return float(np.mean(np.abs(y - p)))


def mape(y, p) -> float:
    """Mean absolute percentage error, in percent."""
    y, p = _arrays(y, p)
    if (y <= 0).any():
        raise ValueError("MAPE needs positive targets")
    return float(np.mean(np.abs(y - p) / y) * 100.0)


def score(y, p) -> dict:
    """Return {'mae': ..., 'mape': ..., 'n': ...}."""
    return {"mae": mae(y, p), "mape": mape(y, p), "n": int(len(np.asarray(y)))}
