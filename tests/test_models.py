import numpy as np
import pytest

from miso.data import add_split_cols, load_main
from miso.features import build_features
from miso.models import get_model


@pytest.fixture(scope="module", params=["day_start", "strict_10am"])
def small(request):
    X, y, m = build_features(add_split_cols(load_main()), request.param)
    rows = m["usable"] & (m["year_ct"] == 2022)
    Xs, ys = X[rows].iloc[:48], y[rows].iloc[:48]
    return Xs, ys


@pytest.mark.parametrize("name", ["ridge", "hgb", "knn"])
def test_fit_predict_small(small, name):
    Xs, ys = small
    model = get_model(name, Xs.columns)
    model.fit(Xs, ys)
    p = model.predict(Xs)
    assert p.shape == (len(Xs),)
    assert np.isfinite(p).all()


def test_hgb_early_stopping_off():
    X, _, _ = build_features(add_split_cols(load_main()))
    assert get_model("hgb", X.columns).get_params()["early_stopping"] is False
