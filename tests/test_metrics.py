import numpy as np
import pytest

from miso.metrics import mae, mape, score


def test_hand_checked_values():
    y, p = [100, 200], [110, 180]
    assert mae(y, p) == pytest.approx(15.0)
    assert mape(y, p) == pytest.approx(10.0)
    assert score(y, p) == {"mae": pytest.approx(15.0), "mape": pytest.approx(10.0), "n": 2}


def test_nan_is_rejected():
    with pytest.raises(ValueError):
        mae([1.0, np.nan], [1.0, 2.0])
