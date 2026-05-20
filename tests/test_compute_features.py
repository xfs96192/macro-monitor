import pandas as pd
import numpy as np
import pytest
from compute_features import (
    align_monthly,
    compute_zscore_pct,
    compute_pearson_matrix,
    compute_rolling_corr,
    compute_leadlag_corr,
    compute_derived_macro,
)


def test_align_monthly_daily_to_month_end():
    s = pd.Series(
        [1.0, 1.1, 1.2, 1.3],
        index=pd.to_datetime(["2024-01-15", "2024-01-31", "2024-02-15", "2024-02-29"]),
    )
    out = align_monthly(s, freq="D")
    assert out.index[0] == pd.Timestamp("2024-01-31")
    assert out.index[1] == pd.Timestamp("2024-02-29")
    assert out.iloc[0] == 1.1
    assert out.iloc[1] == 1.3


def test_align_monthly_quarterly_ffill():
    s = pd.Series(
        [5.0, 5.5],
        index=pd.to_datetime(["2024-03-31", "2024-06-30"]),
    )
    out = align_monthly(s, freq="Q")
    # 2024-04, 2024-05 应从3月数据 ffill
    assert out.loc["2024-04-30"] == 5.0
    assert out.loc["2024-05-31"] == 5.0
    assert out.loc["2024-06-30"] == 5.5


def test_compute_zscore_pct_basic():
    s = pd.Series(np.arange(24, dtype=float),
                  index=pd.date_range("2020-01-31", periods=24, freq="ME"))
    z, p = compute_zscore_pct(s, window_years=5)
    assert len(z) == len(s)
    # 前 11 个应该是 NaN（min_periods=12）
    assert pd.isna(z.iloc[0])
    # 后期 z 应该是正的（最新值高于历史均值）
    assert z.iloc[-1] > 0
    assert 0 <= p.iloc[-1] <= 1


def test_compute_derived_macro_M2_minus_M1():
    macro_wide = pd.DataFrame({
        "M2_yoy": [10.0, 9.0, 8.0],
        "M1_yoy": [5.0, 4.0, 3.0],
    }, index=pd.date_range("2024-01-31", periods=3, freq="ME"))
    spec = {"id": "M2_minus_M1", "derived_from": ["M2_yoy", "M1_yoy"]}
    result = compute_derived_macro(macro_wide, spec)
    assert list(result) == [5.0, 5.0, 5.0]


def test_pearson_matrix_perfect_positive():
    idx = pd.date_range("2020-01-31", periods=24, freq="ME")
    macro = pd.DataFrame({"X": np.arange(24, dtype=float)}, index=idx)
    markets = pd.DataFrame({"Y": np.arange(24, dtype=float) * 2}, index=idx)
    out = compute_pearson_matrix(macro, markets)
    assert abs(out["X"]["Y"] - 1.0) < 1e-9


def test_pearson_matrix_returns_none_when_insufficient():
    idx_a = pd.date_range("2020-01-31", periods=24, freq="ME")
    idx_b = pd.date_range("2024-01-31", periods=2, freq="ME")
    macro = pd.DataFrame({"X": np.arange(24, dtype=float)}, index=idx_a)
    markets = pd.DataFrame({"Y": [1.0, 2.0]}, index=idx_b)
    out = compute_pearson_matrix(macro, markets)
    assert out["X"]["Y"] is None


def test_rolling_corr_length():
    idx = pd.date_range("2020-01-31", periods=36, freq="ME")
    macro = pd.DataFrame({"X": np.random.RandomState(0).randn(36)}, index=idx)
    markets = pd.DataFrame({"Y": np.random.RandomState(1).randn(36)}, index=idx)
    out = compute_rolling_corr(macro, markets, window=24)
    # 36 - 24 + 1 = 13 个有效滚动值
    assert len(out["X"]["Y"]) == 13


def test_leadlag_returns_lag_range():
    idx = pd.date_range("2020-01-31", periods=60, freq="ME")
    rng = np.random.RandomState(42)
    macro = pd.DataFrame({"X": rng.randn(60)}, index=idx)
    markets = pd.DataFrame({"Y": rng.randn(60)}, index=idx)
    out = compute_leadlag_corr(macro, markets, max_lag=6)
    lags = [item["lag"] for item in out["X"]["Y"]]
    assert min(lags) == -6
    assert max(lags) == 6
    assert len(lags) == 13
