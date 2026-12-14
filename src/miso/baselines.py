"""Naive baselines, taken from the leak-safe feature frame (day_start origin)."""
import pandas as pd

VALIDATION_YEARS = (2022, 2023, 2024)


def same_hour_last_week(X: pd.DataFrame) -> pd.Series:
    """Demand at the same hour 168 h earlier (the proposal baseline)."""
    return X["demand_lag168h"]


def same_hour_yesterday(X: pd.DataFrame) -> pd.Series:
    """Demand at the same hour 24 h earlier (the stronger baseline)."""
    return X["demand_lag24h"]


def validation_rows(meta: pd.DataFrame) -> pd.Series:
    """Boolean mask: usable rows in the validation years 2022-2024 that also
    have an EIA forecast, so every method is scored on identical hours.
    Never includes 2025."""
    mask = meta["usable"] & meta["year_ct"].isin(VALIDATION_YEARS) & meta["eia_df"].notna()
    assert not (mask & (meta["year_ct"] == 2025)).any()
    return mask
