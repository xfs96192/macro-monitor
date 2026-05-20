"""特征计算：月度对齐、z-score/百分位、相关性（Pearson/rolling/lead-lag）、JSON 输出。"""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "indicators.yaml"
OUT_DIR = ROOT / "data" / "output"


def align_monthly(s: pd.Series, freq: str) -> pd.Series:
    """将任意频率序列对齐到月末。
    - D (日频): 取月末值
    - M (月频): 移到月末
    - Q (季频): 移到月末后 forward-fill 到月
    """
    s = s.dropna().sort_index()
    if freq == "D":
        return s.resample("ME").last().dropna()
    elif freq == "M":
        new_idx = s.index + pd.offsets.MonthEnd(0)
        return pd.Series(s.values, index=new_idx).sort_index()
    elif freq == "Q":
        new_idx = s.index + pd.offsets.MonthEnd(0)
        s2 = pd.Series(s.values, index=new_idx).sort_index()
        return s2.resample("ME").ffill()
    else:
        raise ValueError(f"unknown freq: {freq}")


def compute_zscore_pct(s: pd.Series, window_years: int = 5):
    """滚动 z-score 与百分位。窗口 = window_years * 12 月，min_periods=12。"""
    window = window_years * 12
    mean = s.rolling(window, min_periods=12).mean()
    std = s.rolling(window, min_periods=12).std()
    z = (s - mean) / std.replace(0, np.nan)

    def _pct(arr):
        if len(arr) < 12:
            return np.nan
        return (arr <= arr[-1]).sum() / len(arr)
    pct = s.rolling(window, min_periods=12).apply(_pct, raw=True)
    return z, pct


def compute_derived_macro(macro_wide: pd.DataFrame, spec: dict) -> pd.Series:
    """根据 indicators.yaml 中的 derived_from 计算派生指标。"""
    parts = spec["derived_from"]
    if spec["id"] == "M2_minus_TSF":
        return macro_wide[parts[0]] - macro_wide[parts[1]]
    if spec["id"] == "M2_minus_M1":
        return macro_wide[parts[0]] - macro_wide[parts[1]]
    if spec["id"] == "M2_minus_GDP":
        return macro_wide[parts[0]] - macro_wide[parts[1]]
    raise ValueError(f"unknown derived id: {spec['id']}")


def compute_pearson_matrix(macro_wide: pd.DataFrame, markets_wide: pd.DataFrame) -> dict:
    """计算每个宏观指标 vs 每个市场标的 的 Pearson ρ。"""
    out = {}
    for ind in macro_wide.columns:
        out[ind] = {}
        for mkt in markets_wide.columns:
            pair = pd.concat([macro_wide[ind], markets_wide[mkt]], axis=1).dropna()
            if len(pair) < 12:
                out[ind][mkt] = None
            else:
                out[ind][mkt] = float(pair.corr().iloc[0, 1])
    return out


def compute_rolling_corr(macro_wide: pd.DataFrame, markets_wide: pd.DataFrame,
                          window: int = 24) -> dict:
    """24M 滚动相关。返回 {ind: {mkt: [{date, rho}]}}"""
    out = {}
    for ind in macro_wide.columns:
        out[ind] = {}
        for mkt in markets_wide.columns:
            pair = pd.concat([macro_wide[ind], markets_wide[mkt]], axis=1).dropna()
            if len(pair) < window:
                out[ind][mkt] = []
                continue
            rc = pair.iloc[:, 0].rolling(window).corr(pair.iloc[:, 1])
            out[ind][mkt] = [
                {"date": d.strftime("%Y-%m-%d"), "rho": float(v)}
                for d, v in rc.dropna().items()
            ]
    return out


def compute_leadlag_corr(macro_wide: pd.DataFrame, markets_wide: pd.DataFrame,
                          max_lag: int = 12) -> dict:
    """lead-lag 互相关。lag>0 表示宏观指标领先市场 k 月。"""
    out = {}
    for ind in macro_wide.columns:
        out[ind] = {}
        for mkt in markets_wide.columns:
            x = macro_wide[ind]
            y = markets_wide[mkt]
            ll = []
            for k in range(-max_lag, max_lag + 1):
                if k >= 0:
                    xx = x.shift(k)
                    yy = y
                else:
                    xx = x
                    yy = y.shift(-k)
                pair = pd.concat([xx, yy], axis=1).dropna()
                if len(pair) < 24:
                    continue
                ll.append({"lag": k, "rho": float(pair.corr().iloc[0, 1])})
            out[ind][mkt] = ll
    return out


# ============ 主流程：组装 JSON ============

def build_macro_heatmap_json(cfg: dict, raw_macro: pd.DataFrame):
    """生成 macro_heatmap.json 与 macro_wide（供相关性计算）。"""
    window_years = cfg["settings"]["zscore_window_years"]

    pivot = raw_macro.pivot(index="date", columns="indicator_id", values="value")
    pivot.index = pd.to_datetime(pivot.index)

    aligned = {}
    freq_map = {}
    for ind in cfg["macro"]:
        if "code" not in ind:
            continue
        if ind["id"] not in pivot.columns:
            continue
        s = pivot[ind["id"]].dropna()
        aligned[ind["id"]] = align_monthly(s, ind["frequency"])
        freq_map[ind["id"]] = ind["frequency"]

    macro_wide = pd.DataFrame(aligned)

    # 派生
    for ind in cfg["macro"]:
        if "derived_from" in ind:
            try:
                macro_wide[ind["id"]] = compute_derived_macro(macro_wide, ind)
            except KeyError:
                continue

    indicators_out = []
    for ind in cfg["macro"]:
        if ind["id"] not in macro_wide.columns:
            continue
        s = macro_wide[ind["id"]].dropna()
        z, p = compute_zscore_pct(s, window_years=window_years)
        series = []
        for date, value in s.items():
            zval = z.loc[date] if date in z.index else None
            pval = p.loc[date] if date in p.index else None
            series.append({
                "date": date.strftime("%Y-%m-%d"),
                "value": float(value) if pd.notna(value) else None,
                "zscore": float(zval) if pd.notna(zval) else None,
                "pct": float(pval) if pd.notna(pval) else None,
            })
        indicators_out.append({
            "id": ind["id"],
            "name": ind["name"],
            "group": ind["group"],
            "direction": ind["direction"],
            "unit": ind.get("unit", ""),
            "frequency": ind.get("frequency", "M"),
            "bipolar_center": ind.get("bipolar_center"),
            "series": series,
        })

    return {
        "as_of": pd.Timestamp.today().strftime("%Y-%m-%d"),
        "indicators": indicators_out,
    }, macro_wide


def build_markets_json(cfg: dict, raw_markets: pd.DataFrame):
    """生成 markets.json + 月度宽表（供相关性计算）。"""
    pivot = raw_markets.pivot(index="date", columns="market_id", values="value")
    pivot.index = pd.to_datetime(pivot.index)

    if "Y10" in pivot.columns and "Y1" in pivot.columns:
        pivot["TermSpread"] = pivot["Y10"] - pivot["Y1"]

    monthly = pivot.resample("ME").last()

    series_out = {}
    for mkt_id in pivot.columns:
        s = pivot[mkt_id].dropna()
        series_out[mkt_id] = [
            {"date": d.strftime("%Y-%m-%d"), "value": float(v)}
            for d, v in s.items()
        ]

    market_meta = []
    for m in cfg["markets"]:
        # 只保留有数据的标的
        if m["id"] not in series_out and m["id"] != "TermSpread":
            continue
        market_meta.append({
            "id": m["id"],
            "name": m["name"],
            "group": m["group"],
            "unit": m.get("unit", ""),
        })

    return {
        "as_of": pd.Timestamp.today().strftime("%Y-%m-%d"),
        "markets": market_meta,
        "series": series_out,
    }, monthly


def build_correlations_json(macro_wide: pd.DataFrame, markets_monthly: pd.DataFrame,
                             cfg: dict) -> dict:
    window = cfg["settings"]["rolling_window_months"]
    max_lag = cfg["settings"]["leadlag_max_months"]
    return {
        "indicators": list(macro_wide.columns),
        "markets": list(markets_monthly.columns),
        "pearson": compute_pearson_matrix(macro_wide, markets_monthly),
        "rolling": compute_rolling_corr(macro_wide, markets_monthly, window=window),
        "leadlag": compute_leadlag_corr(macro_wide, markets_monthly, max_lag=max_lag),
    }


def main():
    with open(CONFIG, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    raw_macro = pd.read_csv(OUT_DIR / "raw_macro.csv", parse_dates=["date"])
    raw_markets = pd.read_csv(OUT_DIR / "raw_markets.csv", parse_dates=["date"])

    macro_json, macro_wide = build_macro_heatmap_json(cfg, raw_macro)
    markets_json, markets_monthly = build_markets_json(cfg, raw_markets)
    corr_json = build_correlations_json(macro_wide, markets_monthly, cfg)

    (OUT_DIR / "macro_heatmap.json").write_text(
        json.dumps(macro_json, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (OUT_DIR / "markets.json").write_text(
        json.dumps(markets_json, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (OUT_DIR / "correlations.json").write_text(
        json.dumps(corr_json, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print(f"✓ 输出 3 个 JSON 到 {OUT_DIR}")
    print(f"  - macro_heatmap.json  ({len(macro_json['indicators'])} 指标)")
    print(f"  - markets.json        ({len(markets_json['markets'])} 标的)")
    print(f"  - correlations.json   ({len(corr_json['indicators'])} × {len(corr_json['markets'])})")


if __name__ == "__main__":
    main()
