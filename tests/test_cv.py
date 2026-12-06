from miso.cv import folds
from miso.data import add_split_cols, load_main
from miso.features import build_features


def test_folds_are_time_ordered_and_skip_2025():
    df = add_split_cols(load_main())
    _, _, meta = build_features(df)
    n = 0
    for vy, tr, va in folds(meta):
        n += 1
        assert meta.loc[tr, "timestamp_utc"].max() < meta.loc[va, "timestamp_utc"].min()
        assert set(meta.loc[va, "year_ct"]) == {vy}
        assert meta.loc[tr | va, "year_ct"].max() <= 2024
    assert n == 3
