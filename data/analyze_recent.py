"""对比近2年(2024-05~2026-05) vs 近10年(2015-2026)的相关性变化，并生成图表。"""
import json, os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Heiti TC', 'STHeiti', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

ROOT = Path(__file__).resolve().parent.parent
OUT_FIG = ROOT / "docs" / "figs"
OUT_FIG.mkdir(exist_ok=True, parents=True)

# ============ 数据准备 ============
raw_macro = pd.read_csv(ROOT / "data/output/raw_macro.csv", parse_dates=["date"])
raw_markets = pd.read_csv(ROOT / "data/output/raw_markets.csv", parse_dates=["date"])

# 把数据 pivot 到月度
def to_monthly(df, val_col, id_col):
    pivot = df.pivot(index="date", columns=id_col, values="value")
    pivot.index = pd.to_datetime(pivot.index)
    return pivot

macro_wide = to_monthly(raw_macro, "value", "indicator_id")
markets_wide = to_monthly(raw_markets, "value", "market_id")

# 月度对齐
def align_monthly(s, freq="auto"):
    s = s.dropna().sort_index()
    if len(s) == 0: return s
    # 自动判断频率
    diff_med = (s.index.to_series().diff().median()).days if len(s) > 1 else 30
    if diff_med < 15:  # 日频
        return s.resample("ME").last().dropna()
    else:  # 月频/季频
        new_idx = s.index + pd.offsets.MonthEnd(0)
        s2 = pd.Series(s.values, index=new_idx).sort_index()
        if diff_med > 60:  # 季频
            return s2.resample("ME").ffill()
        return s2

macro_m = pd.DataFrame({c: align_monthly(macro_wide[c]) for c in macro_wide.columns})

# 派生 M2-社融, M2-M1
if "M2_yoy" in macro_m.columns and "TSF_yoy" in macro_m.columns:
    macro_m["M2_minus_TSF"] = macro_m["M2_yoy"] - macro_m["TSF_yoy"]
if "M2_yoy" in macro_m.columns and "M1_yoy" in macro_m.columns:
    macro_m["M2_minus_M1"] = macro_m["M2_yoy"] - macro_m["M1_yoy"]

markets_m = markets_wide.resample("ME").last()
if "Y10" in markets_m.columns and "Y1" in markets_m.columns:
    markets_m["TermSpread"] = markets_m["Y10"] - markets_m["Y1"]

# 关键指标和标的（用更可读的中文标签）
KEY_INDS = {
    "GDP_real": "GDP不变价",
    "PMI": "PMI",
    "CPI": "CPI",
    "PPI": "PPI",
    "M2_yoy": "M2同比",
    "M1_yoy": "M1同比",
    "TSF_yoy": "社融同比",
    "M2_minus_TSF": "M2-社融剪刀差",
    "M2_minus_M1": "M2-M1剪刀差",
    "export_yoy": "出口同比",
    "import_yoy": "进口同比",
    "industrial_output": "工业增加值",
    "property_invest": "地产投资",
    "housing_starts": "新开工",
    "retail_sales": "社零",
    "US_CPI": "美国CPI",
    "US_PPI": "美国PPI",
    "US_EFFR": "美联邦基金率",
}

KEY_MKTS = {
    "Y10": "10Y国债",
    "Y1": "1Y国债",
    "TermSpread": "期限利差",
    "HS300": "沪深300",
    "WindAllA": "万得全A",
    "CYB": "创业板指",
    "MTN_AAA_3Y": "AAA中票",
    "MLF_1Y": "MLF1Y",
}

# 仅保留实际有的列
KEY_INDS = {k: v for k, v in KEY_INDS.items() if k in macro_m.columns}
KEY_MKTS = {k: v for k, v in KEY_MKTS.items() if k in markets_m.columns}

def pearson(macro_sub, markets_sub):
    out = {}
    for ind in macro_sub.columns:
        out[ind] = {}
        for mkt in markets_sub.columns:
            pair = pd.concat([macro_sub[ind], markets_sub[mkt]], axis=1).dropna()
            if len(pair) < 6:
                out[ind][mkt] = np.nan
            else:
                out[ind][mkt] = pair.corr().iloc[0, 1]
    return pd.DataFrame(out).T

# 切片
mask_full = (macro_m.index >= "2015-01-01") & (macro_m.index <= "2026-05-31")
mask_recent = (macro_m.index >= "2024-05-01") & (macro_m.index <= "2026-05-31")

mm_full = macro_m.loc[mask_full, list(KEY_INDS.keys())]
mm_recent = macro_m.loc[mask_recent, list(KEY_INDS.keys())]
mk_full = markets_m.loc[mask_full, list(KEY_MKTS.keys())]
mk_recent = markets_m.loc[mask_recent, list(KEY_MKTS.keys())]

corr_full = pearson(mm_full, mk_full)
corr_recent = pearson(mm_recent, mk_recent)

corr_full.index = [KEY_INDS[i] for i in corr_full.index]
corr_full.columns = [KEY_MKTS[c] for c in corr_full.columns]
corr_recent.index = [KEY_INDS[i] for i in corr_recent.index]
corr_recent.columns = [KEY_MKTS[c] for c in corr_recent.columns]

# 保存为CSV供文章引用
corr_full.to_csv(OUT_FIG / "corr_full_10y.csv")
corr_recent.to_csv(OUT_FIG / "corr_recent_2y.csv")

# 打印差异 top
print("\n=== ρ 变化最大的关系（近2年 - 近10年）===")
diff = corr_recent - corr_full
flat = []
for ind in diff.index:
    for mkt in diff.columns:
        d = diff.loc[ind, mkt]
        rf = corr_full.loc[ind, mkt]
        rr = corr_recent.loc[ind, mkt]
        if pd.notna(d):
            flat.append((ind, mkt, rf, rr, d))
flat.sort(key=lambda x: abs(x[4]), reverse=True)
print(f"{'指标':<18} {'标的':<10} {'10年ρ':>8} {'2年ρ':>8} {'变化':>8}")
for ind, mkt, rf, rr, d in flat[:25]:
    print(f"{ind:<18} {mkt:<10} {rf:+.3f}   {rr:+.3f}   {d:+.3f}")


# ============ 图表 1：相关性矩阵对比热力图（近10年 vs 近2年） ============
fig, axes = plt.subplots(1, 2, figsize=(15, 9), dpi=120)
for ax, mat, title in zip(axes, [corr_full, corr_recent],
                           ["近10年 (2015-2026)", "近2年 (2024.5-2026.5)"]):
    m = mat.values.astype(float)
    im = ax.imshow(m, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(mat.columns)))
    ax.set_xticklabels(mat.columns, rotation=45, ha="right", fontsize=9)
    ax.set_yticks(range(len(mat.index)))
    ax.set_yticklabels(mat.index, fontsize=9)
    for i in range(len(mat.index)):
        for j in range(len(mat.columns)):
            v = m[i, j]
            if pd.notna(v):
                color = "white" if abs(v) > 0.5 else "black"
                ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                        color=color, fontsize=7.5)
    ax.set_title(title, fontsize=12, fontweight="bold")

fig.colorbar(im, ax=axes, fraction=0.025, pad=0.02, label="Pearson ρ")
fig.suptitle("相关性矩阵对比：近10年 vs 近2年", fontsize=14, fontweight="bold", y=1.02)
plt.savefig(OUT_FIG / "fig_compare_corr_matrix.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_compare_corr_matrix.png")


# ============ 图表 2：ρ 变化最大的 Top 12 双柱对比 ============
top_n = 15
top_pairs = flat[:top_n]
labels = [f"{p[0]} × {p[1]}" for p in top_pairs]
rho_full = [p[2] for p in top_pairs]
rho_recent = [p[3] for p in top_pairs]

fig, ax = plt.subplots(figsize=(12, 8), dpi=130)
x = np.arange(len(labels))
w = 0.4
b1 = ax.barh(x - w/2, rho_full, w, label="近10年 (2015-2026)", color="#9ca3af")
b2 = ax.barh(x + w/2, rho_recent, w, label="近2年 (2024.5-2026.5)", color="#2563eb")
ax.set_yticks(x)
ax.set_yticklabels(labels, fontsize=9)
ax.axvline(0, color="black", lw=0.5)
ax.set_xlim(-1, 1)
ax.set_xlabel("Pearson ρ")
ax.invert_yaxis()
ax.legend(loc="lower right")
ax.set_title("近2年关系变化最大的 Top 15 配对", fontsize=12, fontweight="bold")
ax.grid(axis="x", alpha=0.3)
for i, (rf, rr) in enumerate(zip(rho_full, rho_recent)):
    ax.text(rf, i - w/2, f"{rf:+.2f}", va="center",
            ha="left" if rf >= 0 else "right", fontsize=7, color="#666")
    ax.text(rr, i + w/2, f"{rr:+.2f}", va="center",
            ha="left" if rr >= 0 else "right", fontsize=7, color="#2563eb",
            fontweight="bold")
plt.tight_layout()
plt.savefig(OUT_FIG / "fig_rho_shift_top15.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_rho_shift_top15.png")


# ============ 图表 3：CPI/PPI 的滚动相关变化（与 Y10、HS300、WindAllA） ============
def rolling_corr(s1, s2, window=24):
    pair = pd.concat([s1, s2], axis=1).dropna()
    if len(pair) < window:
        return pd.Series()
    return pair.iloc[:, 0].rolling(window).corr(pair.iloc[:, 1])

fig, axes = plt.subplots(2, 1, figsize=(13, 8), dpi=130, sharex=True)
for ax, ind_id, title in zip(axes, ["CPI", "PPI"],
                              ["CPI:当月同比", "PPI:全部工业品当月同比"]):
    if ind_id not in macro_m.columns:
        continue
    for mkt_id, mkt_name, color in [("Y10", "10Y国债", "#1f77b4"),
                                      ("HS300", "沪深300", "#2ca02c"),
                                      ("WindAllA", "万得全A", "#d62728")]:
        if mkt_id not in markets_m.columns:
            continue
        rc = rolling_corr(macro_m[ind_id], markets_m[mkt_id], window=24)
        ax.plot(rc.index, rc.values, lw=1.6, label=mkt_name, color=color, alpha=0.9)

    # 标注近2年区域
    ax.axvspan(pd.Timestamp("2024-05-01"), pd.Timestamp("2026-05-31"),
                alpha=0.15, color="orange", label="近2年区间")
    ax.axhline(0, color="gray", lw=0.7)
    ax.set_ylim(-1, 1)
    ax.set_title(f"{title} 与各标的的 24M 滚动相关性",
                  fontsize=11, fontweight="bold")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=9, ncol=4)
fig.suptitle("CPI/PPI 与股债的关系如何随时间变化？", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(OUT_FIG / "fig_rolling_cpippi.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_rolling_cpippi.png")


# ============ 图表 4：地产投资、出口与 10Y 国债走势（叠加，标注近2年） ============
fig, axes = plt.subplots(2, 1, figsize=(13, 7.5), dpi=130, sharex=True)
ax1 = axes[0]
ax1b = ax1.twinx()
if "property_invest" in macro_m.columns:
    s = macro_m["property_invest"].dropna()
    ax1.plot(s.index, s.values, color="#d62728", lw=1.6, label="地产投资累计同比(左)")
ax1b.plot(markets_m.index, markets_m["Y10"].values, color="#1f77b4", lw=1.6, label="10Y国债(右,%)")
ax1.axvspan(pd.Timestamp("2024-05-01"), pd.Timestamp("2026-05-31"), alpha=0.15, color="orange")
ax1.set_ylabel("地产投资同比(%)", color="#d62728")
ax1b.set_ylabel("10Y国债(%)", color="#1f77b4")
ax1.set_title("地产投资 vs 10Y国债", fontsize=11, fontweight="bold")
ax1.axhline(0, color="gray", lw=0.5, ls=":")
ax1.grid(alpha=0.3)
l1, lab1 = ax1.get_legend_handles_labels()
l2, lab2 = ax1b.get_legend_handles_labels()
ax1.legend(l1 + l2, lab1 + lab2, loc="upper right", fontsize=9)

ax2 = axes[1]
ax2b = ax2.twinx()
if "export_yoy" in macro_m.columns:
    s = macro_m["export_yoy"].dropna()
    ax2.plot(s.index, s.values, color="#ff7f0e", lw=1.6, label="出口当月同比(左)")
ax2b.plot(markets_m.index, markets_m["HS300"].values, color="#2ca02c", lw=1.6, label="沪深300(右)")
ax2.axvspan(pd.Timestamp("2024-05-01"), pd.Timestamp("2026-05-31"), alpha=0.15, color="orange")
ax2.set_ylabel("出口同比(%)", color="#ff7f0e")
ax2b.set_ylabel("沪深300", color="#2ca02c")
ax2.set_title("出口 vs 沪深300", fontsize=11, fontweight="bold")
ax2.axhline(0, color="gray", lw=0.5, ls=":")
ax2.grid(alpha=0.3)
l1, lab1 = ax2.get_legend_handles_labels()
l2, lab2 = ax2b.get_legend_handles_labels()
ax2.legend(l1 + l2, lab1 + lab2, loc="upper right", fontsize=9)

fig.suptitle("两个最强关系的 10 年走势（橙色区为近2年）", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(OUT_FIG / "fig_property_export.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_property_export.png")


# ============ 图表 5：万得全A 与 10Y 滚动相关（股债跷跷板的演化） ============
fig, ax = plt.subplots(figsize=(13, 4.5), dpi=130)
pairs_to_plot = [
    ("HS300", "沪深300", "#1f77b4"),
    ("WindAllA", "万得全A", "#d62728"),
    ("CYB", "创业板指", "#2ca02c"),
]
for mkt_id, mkt_name, color in pairs_to_plot:
    if mkt_id not in markets_m.columns: continue
    rc = rolling_corr(markets_m["Y10"], markets_m[mkt_id], window=24)
    ax.plot(rc.index, rc.values, lw=1.7, label=mkt_name, color=color, alpha=0.9)

ax.axvspan(pd.Timestamp("2024-05-01"), pd.Timestamp("2026-05-31"),
            alpha=0.15, color="orange", label="近2年区间")
ax.axhline(0, color="gray", lw=0.7)
ax.set_ylim(-1, 1)
ax.set_title("股债跷跷板的演化：10Y国债 vs 各股指 24M 滚动相关",
              fontsize=12, fontweight="bold")
ax.grid(alpha=0.3)
ax.legend(loc="lower left", fontsize=9, ncol=4)
plt.tight_layout()
plt.savefig(OUT_FIG / "fig_stockbond_seesaw.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_stockbond_seesaw.png")


# ============ 图表 6：流动性指标对比（M2/M1/社融，与 Y10） ============
fig, ax = plt.subplots(figsize=(13, 5), dpi=130)
for ind_id, ind_name, color in [
    ("M2_yoy", "M2同比", "#1f77b4"),
    ("M1_yoy", "M1同比", "#ff7f0e"),
    ("TSF_yoy", "社融存量同比", "#2ca02c"),
    ("M2_minus_M1", "M2-M1剪刀差", "#9467bd"),
]:
    if ind_id not in macro_m.columns: continue
    rc = rolling_corr(macro_m[ind_id], markets_m["Y10"], window=24)
    ax.plot(rc.index, rc.values, lw=1.6, label=ind_name, color=color, alpha=0.9)

ax.axvspan(pd.Timestamp("2024-05-01"), pd.Timestamp("2026-05-31"),
            alpha=0.15, color="orange", label="近2年区间")
ax.axhline(0, color="gray", lw=0.7)
ax.set_ylim(-1, 1)
ax.set_title("流动性指标与 10Y 国债的 24M 滚动相关性",
              fontsize=12, fontweight="bold")
ax.grid(alpha=0.3)
ax.legend(loc="lower left", fontsize=9, ncol=5)
plt.tight_layout()
plt.savefig(OUT_FIG / "fig_liquidity_y10.png", bbox_inches="tight", dpi=130)
plt.close()
print(f"✓ saved {OUT_FIG}/fig_liquidity_y10.png")


# ============ 输出关键近2年数据切片 ============
print("\n=== 近2年（2024.5-2026.5）几个关键统计 ===")
recent_macro = macro_m.loc["2024-05":"2026-05"]
recent_mkt = markets_m.loc["2024-05":"2026-05"]
print("Y10 区间:", recent_mkt["Y10"].min(), "~", recent_mkt["Y10"].max(),
      "mean:", recent_mkt["Y10"].mean())
print("CPI 区间:", recent_macro["CPI"].min(), "~", recent_macro["CPI"].max())
print("PPI 区间:", recent_macro["PPI"].min(), "~", recent_macro["PPI"].max())
if "property_invest" in recent_macro.columns:
    print("地产投资:", recent_macro["property_invest"].min(), "~", recent_macro["property_invest"].max())
print("HS300:", recent_mkt["HS300"].min(), "~", recent_mkt["HS300"].max())

print("\n✓ All figures saved to", OUT_FIG)
