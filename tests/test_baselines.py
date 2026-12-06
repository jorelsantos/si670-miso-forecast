from miso.baselines import validation_rows
from miso.data import add_split_cols, load_main
from miso.features import build_features


def test_validation_rows_exclude_2025():
    _, _, meta = build_features(add_split_cols(load_main()))
    mask = validation_rows(meta)
    assert mask.sum() > 25_000
    assert set(meta.loc[mask, "year_ct"].unique()) == {2022, 2023, 2024}
