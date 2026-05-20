# 宏观监测系统 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 从零搭建本地宏观监测网页系统，包含宏观指标热力图（参考图风格）与宏观-股债关系分析两大模块，数据从 iChoice 拉取并落地为 JSON。

**Architecture:** Python ETL (iChoice EMQuantAPI → CSV → JSON) + Vite/React/Tailwind/shadcn 前端。相关性在 Python 端预算后写入 JSON，前端仅做切片与渲染。

**Tech Stack:** Python 3.11 + pandas + numpy + pyyaml + pytest（数据层）；Vite + React 19 + TypeScript + Tailwind 4 + shadcn/ui + Recharts（前端）。

**Reference Spec:** `docs/2026-05-14-design.md`

---

## 文件结构

```
~/Desktop/宏观监测系统/
├── .gitignore
├── README.md
├── update.sh
├── requirements.txt
├── config/
│   └── indicators.yaml
├── data/
│   ├── fetch_macro.py
│   ├── fetch_markets.py
│   ├── compute_features.py
│   └── output/                       (gitignored)
├── tests/
│   ├── conftest.py
│   └── test_compute_features.py
└── frontend/
    ├── package.json, vite.config.ts, tsconfig.json, tailwind.config.js, index.html
    └── src/
        ├── main.tsx, App.tsx, index.css
        ├── types/index.ts
        ├── lib/{data.ts, colorScale.ts, utils.ts}
        ├── context/AppContext.tsx
        ├── components/ui/...
        ├── components/MacroHeatmap/{index.tsx, ColorCell.tsx, IndicatorRow.tsx, TimeRangePicker.tsx}
        └── components/RelationPanel/{index.tsx, DualAxisChart.tsx, MiniHeatmap.tsx, RollingCorrChart.tsx, LeadLagBar.tsx, IndicatorPicker.tsx, MarketPicker.tsx}
```

---

## Task 1: 项目骨架与 indicators.yaml 配置

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `config/indicators.yaml`

- [ ] **Step 1.1: 写 .gitignore**

Create `/Users/fanshengxia/Desktop/宏观监测系统/.gitignore`:

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
data/output/
frontend/node_modules/
frontend/dist/
.DS_Store
*.egg-info/
```

- [ ] **Step 1.2: 写 requirements.txt**

Create `/Users/fanshengxia/Desktop/宏观监测系统/requirements.txt`:

```
pandas>=2.0
numpy>=1.24
pyyaml>=6.0
pytest>=7.4
```

- [ ] **Step 1.3: 写 indicators.yaml**

Create `/Users/fanshengxia/Desktop/宏观监测系统/config/indicators.yaml`:

```yaml
# 宏观指标元数据
# direction: positive(高=好,绿) | negative(高=差,红) | bipolar(偏离中性=差)
macro:
  - id: GDP_nominal
    name: "GDP:现价当季同比"
    group: "经济总量"
    code: "EMM01526652"
    frequency: "Q"
    direction: positive
    unit: "%"
  - id: GDP_real
    name: "GDP:不变价当季同比"
    group: "经济总量"
    code: "EMM00000012"
    frequency: "Q"
    direction: positive
    unit: "%"
  - id: PMI
    name: "PMI"
    group: "经济总量"
    code: "EMM00121996"
    frequency: "M"
    direction: positive
    unit: ""
  - id: retail_sales
    name: "社会消费品零售总额当月同比"
    group: "消费"
    code: "EMM00057742"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: property_sales
    name: "商品房销售额累计同比"
    group: "投资-地产"
    code: "EMM00057779"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: housing_starts
    name: "房屋新开工面积累计同比"
    group: "投资-地产"
    code: "EMM00057781"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: housing_completion
    name: "房屋竣工面积累计同比"
    group: "投资-地产"
    code: "EMM00057786"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: property_invest
    name: "房地产开发投资完成额累计同比"
    group: "投资-地产"
    code: "EMM00057793"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: infra_invest
    name: "基础设施建设投资额同比"
    group: "投资-基建"
    code: "EMM00088371"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: industrial_output
    name: "工业增加值当月同比"
    group: "投资-制造业"
    code: "EMM00008445"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: industrial_profit
    name: "工业企业利润总额当月同比"
    group: "投资-制造业"
    code: "EMM01646501"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: import_yoy
    name: "进口金额当月同比"
    group: "进出口"
    code: "EMM00050157"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: export_yoy
    name: "出口金额当月同比"
    group: "进出口"
    code: "EMM00050158"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: CPI
    name: "CPI:当月同比"
    group: "通胀"
    code: "EMM00072301"
    frequency: "M"
    direction: bipolar
    unit: "%"
    bipolar_center: 2.0
  - id: PPI
    name: "PPI:全部工业品当月同比"
    group: "通胀"
    code: "EMM00073348"
    frequency: "M"
    direction: bipolar
    unit: "%"
    bipolar_center: 0.0
  - id: TSF_yoy
    name: "社融存量同比"
    group: "流动性"
    code: "EMM00088684"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: M2_yoy
    name: "M2同比"
    group: "流动性"
    code: "EMM00087086"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: M1_yoy
    name: "M1同比"
    group: "流动性"
    code: "EMM00087117"
    frequency: "M"
    direction: positive
    unit: "%"
  - id: M2_minus_TSF
    name: "M2-社融剪刀差"
    group: "流动性"
    derived_from: ["M2_yoy", "TSF_yoy"]
    frequency: "M"
    direction: bipolar
    unit: "%"
    bipolar_center: 0.0
  - id: M2_minus_M1
    name: "M2-M1剪刀差"
    group: "流动性"
    derived_from: ["M2_yoy", "M1_yoy"]
    frequency: "M"
    direction: bipolar
    unit: "%"
    bipolar_center: 0.0
  - id: US_EFFR
    name: "美国:有效联邦基金利率"
    group: "海外"
    code: "E0014567"
    frequency: "M"
    direction: bipolar
    unit: "%"
    bipolar_center: 2.5
  - id: US_CPI
    name: "美国:CPI当月同比"
    group: "海外"
    code: "EMG00072329"
    frequency: "M"
    direction: negative
    unit: "%"
  - id: US_PPI
    name: "美国:PPI最终需求季调"
    group: "海外"
    code: "EMG00098311"
    frequency: "M"
    direction: bipolar
    unit: ""
    bipolar_center: 140
  - id: US_nonfarm
    name: "美国:新增非农就业季调"
    group: "海外"
    code: "EMG00120010"
    frequency: "M"
    direction: positive
    unit: "千人"
  - id: US_ISM_new_orders
    name: "美国:ISM制造业PMI新订单"
    group: "海外"
    code: "EMG00125832"
    frequency: "M"
    direction: positive
    unit: ""
  - id: EU_PMI
    name: "欧元区:制造业PMI"
    group: "海外"
    code: "EMG00122003"
    frequency: "M"
    direction: positive
    unit: ""

# 市场标的元数据
markets:
  - id: Y10
    name: "10Y国债"
    group: "国债收益率"
    code: "E1000180"
    source: "edb"
    unit: "%"
  - id: Y1
    name: "1Y国债"
    group: "国债收益率"
    code: "E1000172"
    source: "edb"
    unit: "%"
  - id: TermSpread
    name: "期限利差(10Y-1Y)"
    group: "国债收益率"
    derived_from: ["Y10", "Y1"]
    unit: "%"
  - id: MTN_AAA_3Y
    name: "AAA中票 3Y"
    group: "信用债"
    code: "E1000590"
    source: "edb"
    unit: "%"
  - id: CityInv_AAplus_3Y
    name: "AA+城投 3Y"
    group: "信用债"
    code: "E1702579"
    source: "edb"
    unit: "%"
  - id: NCD_AAA_1Y
    name: "同业存单AAA 1Y"
    group: "信用债"
    code: "E1706149"
    source: "edb"
    unit: "%"
  - id: HS300
    name: "沪深300"
    group: "股指"
    code: "000300.SH"
    source: "csd"
    unit: ""
  - id: ZZ500
    name: "中证500"
    group: "股指"
    code: "000905.SH"
    source: "csd"
    unit: ""
  - id: CYB
    name: "创业板指"
    group: "股指"
    code: "399006.SZ"
    source: "csd"
    unit: ""
  - id: WindAllA
    name: "万得全A"
    group: "股指"
    code: "800000.EI"
    source: "csd"
    unit: ""
  - id: DR007
    name: "DR007"
    group: "资金利率"
    code: "DR007.IB"
    source: "csd"
    unit: "%"
  - id: SHIBOR_3M
    name: "SHIBOR 3M"
    group: "资金利率"
    code: "Shibor3M.IR"
    source: "csd"
    unit: "%"
  - id: MLF_1Y
    name: "MLF 1Y"
    group: "政策利率"
    code: "EMM00650875"
    source: "edb"
    unit: "%"
  - id: LPR_1Y
    name: "LPR 1Y"
    group: "政策利率"
    code: "EMM00071396"
    source: "edb"
    unit: "%"

settings:
  start_date: "2015-01-01"
  rolling_window_months: 24
  leadlag_max_months: 12
  zscore_window_years: 5
```

- [ ] **Step 1.4: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add .gitignore requirements.txt config/indicators.yaml
git commit -m "chore: 项目骨架与指标元数据配置"
```

---

## Task 2: fetch_macro.py — 拉取宏观月度数据

**Files:**
- Create: `data/fetch_macro.py`

- [ ] **Step 2.1: 写 fetch_macro.py**

Create `/Users/fanshengxia/Desktop/宏观监测系统/data/fetch_macro.py`:

```python
"""从 iChoice EMQuantAPI 拉取所有宏观指标，输出 raw_macro.csv (long format)。"""
import sys, os, subprocess
import pandas as pd
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "indicators.yaml"
OUT_DIR = ROOT / "data" / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_CSV = OUT_DIR / "raw_macro.csv"


def setup_emquant():
    try:
        import EmQuantAPI
        return True
    except ImportError:
        pass
    home = os.path.expanduser("~")
    desktop = os.path.join(home, "Desktop")
    candidates = [
        f"{home}/Desktop/ichoice_data/ichoice/EMQuantAPI_Python/python3",
        f"{home}/Desktop/ichoice/EMQuantAPI_Python/python3",
    ]
    if os.path.isdir(desktop):
        for d in os.listdir(desktop):
            p = os.path.join(desktop, d, "ichoice", "EMQuantAPI_Python", "python3")
            if os.path.isdir(p):
                candidates.insert(0, p)
    sdk_dir = next((p for p in candidates if os.path.isfile(os.path.join(p, "EmQuantAPI.py"))), None)
    if not sdk_dir:
        print("ERROR: EmQuantAPI SDK not found.")
        return False
    sys.path.insert(0, sdk_dir)
    try:
        if not any(os.path.isfile(os.path.join(p, "EmQuantAPI.pth")) for p in sys.path if "site-packages" in p):
            subprocess.run([sys.executable, "installEmQuantAPI.py"], cwd=sdk_dir, capture_output=True)
    except Exception:
        pass
    return True


def parse_edb(data, name):
    if not isinstance(data, pd.DataFrame):
        print(f"  [SKIP] {name}: ErrorCode={getattr(data, 'ErrorCode', 'NA')}, msg={getattr(data, 'ErrorMsg', 'NA')}")
        return None
    df = data[["DATES", "RESULT"]].copy()
    df["DATES"] = pd.to_datetime(df["DATES"], format="%Y/%m/%d")
    df["RESULT"] = pd.to_numeric(df["RESULT"], errors="coerce")
    df = df.dropna().sort_values("DATES")
    df.columns = ["date", "value"]
    df["indicator_id"] = name
    return df[["indicator_id", "date", "value"]]


def main():
    if not setup_emquant():
        sys.exit(1)
    from EmQuantAPI import c

    with open(CONFIG, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    start = cfg["settings"]["start_date"]
    end = pd.Timestamp.today().strftime("%Y-%m-%d")

    r = c.start(f"UserName={os.environ['ICHOICE_USERNAME']},Password={os.environ['ICHOICE_PASSWORD']},ForceLogin=1")
    if r.ErrorCode != 0:
        print(f"Login failed: {r.ErrorMsg}")
        sys.exit(1)
    print("Login OK")

    rows = []
    try:
        for ind in cfg["macro"]:
            if "code" not in ind:
                continue  # derived，跳过
            print(f"Fetching {ind['id']} ({ind['code']})...")
            data = c.edb(ind["code"], f"StartDate={start},EndDate={end},Ispandas=1")
            df = parse_edb(data, ind["id"])
            if df is not None:
                rows.append(df)
                print(f"  OK: {len(df)} rows, {df['date'].min().date()} → {df['date'].max().date()}")
    finally:
        c.stop()

    if not rows:
        print("ERROR: no data fetched")
        sys.exit(1)

    out = pd.concat(rows, ignore_index=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"\n✓ {OUT_CSV} 共 {out['indicator_id'].nunique()} 指标 / {len(out)} 行")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2.2: Smoke test 运行**

```bash
cd ~/Desktop/宏观监测系统
/opt/homebrew/bin/python3.11 data/fetch_macro.py
```

Expected: 至少 20 个指标成功拉取（其中 derived 类指标跳过是正常），输出 `data/output/raw_macro.csv`。若某些指标 SKIP，记录失败的 id，后续在 indicators.yaml 中可手动修复代码。

- [ ] **Step 2.3: 验证 CSV**

```bash
python3 -c "import pandas as pd; df = pd.read_csv('data/output/raw_macro.csv'); print(df.groupby('indicator_id').size().sort_values())"
```

Expected: 每个指标至少 30 个月数据。

- [ ] **Step 2.4: Commit**

```bash
git add data/fetch_macro.py
git commit -m "feat(data): 宏观月度指标iChoice拉取脚本"
```

---

## Task 3: fetch_markets.py — 拉取市场标的日频数据

**Files:**
- Create: `data/fetch_markets.py`

- [ ] **Step 3.1: 写 fetch_markets.py**

Create `/Users/fanshengxia/Desktop/宏观监测系统/data/fetch_markets.py`:

```python
"""从 iChoice 拉取市场标的（国债/信用债/股指/利率），输出 raw_markets.csv (long format, 日频)。"""
import sys, os, subprocess
import pandas as pd
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "indicators.yaml"
OUT_DIR = ROOT / "data" / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_CSV = OUT_DIR / "raw_markets.csv"


def setup_emquant():
    try:
        import EmQuantAPI
        return True
    except ImportError:
        pass
    home = os.path.expanduser("~")
    desktop = os.path.join(home, "Desktop")
    candidates = [
        f"{home}/Desktop/ichoice_data/ichoice/EMQuantAPI_Python/python3",
        f"{home}/Desktop/ichoice/EMQuantAPI_Python/python3",
    ]
    if os.path.isdir(desktop):
        for d in os.listdir(desktop):
            p = os.path.join(desktop, d, "ichoice", "EMQuantAPI_Python", "python3")
            if os.path.isdir(p):
                candidates.insert(0, p)
    sdk_dir = next((p for p in candidates if os.path.isfile(os.path.join(p, "EmQuantAPI.py"))), None)
    if not sdk_dir:
        return False
    sys.path.insert(0, sdk_dir)
    try:
        if not any(os.path.isfile(os.path.join(p, "EmQuantAPI.pth")) for p in sys.path if "site-packages" in p):
            subprocess.run([sys.executable, "installEmQuantAPI.py"], cwd=sdk_dir, capture_output=True)
    except Exception:
        pass
    return True


def parse_edb(data, name):
    if not isinstance(data, pd.DataFrame):
        print(f"  [SKIP] {name}: ErrorCode={getattr(data, 'ErrorCode', 'NA')}")
        return None
    df = data[["DATES", "RESULT"]].copy()
    df["DATES"] = pd.to_datetime(df["DATES"], format="%Y/%m/%d")
    df["RESULT"] = pd.to_numeric(df["RESULT"], errors="coerce")
    df = df.dropna().sort_values("DATES")
    df.columns = ["date", "value"]
    df["market_id"] = name
    return df[["market_id", "date", "value"]]


def parse_csd(data, name):
    if not isinstance(data, pd.DataFrame):
        print(f"  [SKIP] {name}: ErrorCode={getattr(data, 'ErrorCode', 'NA')}")
        return None
    df = data[["DATES", "CLOSE"]].copy()
    df["DATES"] = pd.to_datetime(df["DATES"], format="%Y/%m/%d")
    df["CLOSE"] = pd.to_numeric(df["CLOSE"], errors="coerce")
    df = df.dropna().sort_values("DATES")
    df.columns = ["date", "value"]
    df["market_id"] = name
    return df[["market_id", "date", "value"]]


def main():
    if not setup_emquant():
        sys.exit(1)
    from EmQuantAPI import c

    with open(CONFIG, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    start = cfg["settings"]["start_date"]
    end = pd.Timestamp.today().strftime("%Y-%m-%d")

    r = c.start(f"UserName={os.environ['ICHOICE_USERNAME']},Password={os.environ['ICHOICE_PASSWORD']},ForceLogin=1")
    if r.ErrorCode != 0:
        print(f"Login failed: {r.ErrorMsg}")
        sys.exit(1)
    print("Login OK")

    rows = []
    try:
        for m in cfg["markets"]:
            if "code" not in m:
                continue  # derived
            print(f"Fetching {m['id']} ({m['code']})...")
            if m["source"] == "edb":
                data = c.edb(m["code"], f"StartDate={start},EndDate={end},Ispandas=1")
                df = parse_edb(data, m["id"])
            else:
                data = c.csd(m["code"], "CLOSE", start, end, "Ispandas=1")
                df = parse_csd(data, m["id"])
            if df is not None:
                rows.append(df)
                print(f"  OK: {len(df)} rows")
    finally:
        c.stop()

    if not rows:
        print("ERROR: no data fetched")
        sys.exit(1)

    out = pd.concat(rows, ignore_index=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"\n✓ {OUT_CSV} 共 {out['market_id'].nunique()} 标的 / {len(out)} 行")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3.2: Smoke test**

```bash
cd ~/Desktop/宏观监测系统
/opt/homebrew/bin/python3.11 data/fetch_markets.py
```

Expected: 至少 11 个标的成功拉取（TermSpread 是 derived 故跳过），输出 `data/output/raw_markets.csv`。

- [ ] **Step 3.3: Commit**

```bash
git add data/fetch_markets.py
git commit -m "feat(data): 市场标的日频iChoice拉取脚本"
```

---

## Task 4: compute_features.py — 数据对齐与 z-score

**Files:**
- Create: `data/compute_features.py`
- Create: `tests/conftest.py`
- Create: `tests/test_compute_features.py`

- [ ] **Step 4.1: 写 conftest.py（pytest 路径配置）**

Create `/Users/fanshengxia/Desktop/宏观监测系统/tests/conftest.py`:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data"))
```

- [ ] **Step 4.2: 写测试 — z-score 与百分位（先 fail）**

Create `/Users/fanshengxia/Desktop/宏观监测系统/tests/test_compute_features.py`:

```python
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
    s = pd.Series(np.arange(10, dtype=float),
                  index=pd.date_range("2020-01-31", periods=10, freq="ME"))
    z, p = compute_zscore_pct(s, window_years=5)
    assert len(z) == len(s)
    # 后期值应该有正z-score（高于早期）
    assert z.iloc[-1] > z.iloc[0]
    assert 0 <= p.iloc[-1] <= 1


def test_compute_derived_macro_M2_minus_M1():
    macro_wide = pd.DataFrame({
        "M2_yoy": [10.0, 9.0, 8.0],
        "M1_yoy": [5.0, 4.0, 3.0],
    }, index=pd.date_range("2024-01-31", periods=3, freq="ME"))
    spec = {"id": "M2_minus_M1", "derived_from": ["M2_yoy", "M1_yoy"]}
    result = compute_derived_macro(macro_wide, spec)
    assert list(result) == [5.0, 5.0, 5.0]
```

- [ ] **Step 4.3: 运行测试确认失败**

```bash
cd ~/Desktop/宏观监测系统
pytest tests/test_compute_features.py -x 2>&1 | head -20
```

Expected: `ModuleNotFoundError: No module named 'compute_features'` 或类似。

- [ ] **Step 4.4: 写 compute_features.py 的基础函数**

Create `/Users/fanshengxia/Desktop/宏观监测系统/data/compute_features.py`:

```python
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
    # 百分位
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
```

- [ ] **Step 4.5: 运行 align / zscore / derived 测试**

```bash
cd ~/Desktop/宏观监测系统
pytest tests/test_compute_features.py -v -k "align or zscore or derived"
```

Expected: PASS 4 个测试。

- [ ] **Step 4.6: Commit**

```bash
git add data/compute_features.py tests/conftest.py tests/test_compute_features.py
git commit -m "feat(data): 月度对齐与z-score基础函数 + 单元测试"
```

---

## Task 5: compute_features.py — 相关性计算测试

**Files:**
- Modify: `tests/test_compute_features.py`

- [ ] **Step 5.1: 追加相关性测试**

Append to `/Users/fanshengxia/Desktop/宏观监测系统/tests/test_compute_features.py`:

```python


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
```

- [ ] **Step 5.2: 运行全部相关性测试**

```bash
cd ~/Desktop/宏观监测系统
pytest tests/test_compute_features.py -v
```

Expected: 全部 8 个测试 PASS。

- [ ] **Step 5.3: Commit**

```bash
git add tests/test_compute_features.py
git commit -m "test(data): 增加相关性/滚动/lead-lag单元测试"
```

---

## Task 6: compute_features.py — JSON 序列化主流程

**Files:**
- Modify: `data/compute_features.py`

- [ ] **Step 6.1: 在 compute_features.py 末尾追加主流程**

Append to `/Users/fanshengxia/Desktop/宏观监测系统/data/compute_features.py`:

```python


def build_macro_heatmap_json(cfg: dict, raw_macro: pd.DataFrame) -> dict:
    """生成 macro_heatmap.json。"""
    window_years = cfg["settings"]["zscore_window_years"]
    indicators_out = []

    # 先把 long 转 wide
    pivot = raw_macro.pivot(index="date", columns="indicator_id", values="value")
    pivot.index = pd.to_datetime(pivot.index)

    # 对齐到月末
    aligned = {}
    for ind in cfg["macro"]:
        if "code" not in ind:
            continue
        if ind["id"] not in pivot.columns:
            continue
        s = pivot[ind["id"]].dropna()
        aligned[ind["id"]] = align_monthly(s, ind["frequency"])

    macro_wide = pd.DataFrame(aligned)

    # 派生指标
    for ind in cfg["macro"]:
        if "derived_from" in ind:
            try:
                macro_wide[ind["id"]] = compute_derived_macro(macro_wide, ind)
            except KeyError:
                continue

    # 构造每个指标的输出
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


def build_markets_json(cfg: dict, raw_markets: pd.DataFrame) -> tuple:
    """生成 markets.json + 月度宽表（供相关性计算）。"""
    pivot = raw_markets.pivot(index="date", columns="market_id", values="value")
    pivot.index = pd.to_datetime(pivot.index)

    # 派生 (TermSpread)
    if "Y10" in pivot.columns and "Y1" in pivot.columns:
        pivot["TermSpread"] = pivot["Y10"] - pivot["Y1"]

    # 月末降频用于相关性
    monthly = pivot.resample("ME").last()

    # markets.json 用日频原始（前端做时间序列展示用）
    series_out = {}
    for mkt_id in pivot.columns:
        s = pivot[mkt_id].dropna()
        series_out[mkt_id] = [
            {"date": d.strftime("%Y-%m-%d"), "value": float(v)}
            for d, v in s.items()
        ]

    market_meta = []
    for m in cfg["markets"]:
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
```

- [ ] **Step 6.2: 运行 main 生成 JSON**

```bash
cd ~/Desktop/宏观监测系统
/opt/homebrew/bin/python3.11 data/compute_features.py
```

Expected: 输出 3 个 JSON 文件到 `data/output/`。

- [ ] **Step 6.3: 验证 JSON 结构**

```bash
python3 -c "
import json
m = json.load(open('data/output/macro_heatmap.json'))
print('macro indicators:', len(m['indicators']))
print('first indicator:', m['indicators'][0]['id'], '|', m['indicators'][0]['name'])
print('first series point:', m['indicators'][0]['series'][0])
"
```

Expected: 至少 20 个指标，每个 series 有 date/value/zscore/pct 字段。

- [ ] **Step 6.4: Commit**

```bash
git add data/compute_features.py
git commit -m "feat(data): JSON序列化主流程 - 输出heatmap/markets/correlations"
```

---

## Task 7: update.sh 编排脚本 + README

**Files:**
- Create: `update.sh`
- Create: `README.md`

- [ ] **Step 7.1: 写 update.sh**

Create `/Users/fanshengxia/Desktop/宏观监测系统/update.sh`:

```bash
#!/usr/bin/env bash
# 一键更新宏观监测系统数据
set -e

ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$ROOT"

PY=${PY:-/opt/homebrew/bin/python3.11}

echo "==> [1/3] 拉取宏观指标..."
$PY data/fetch_macro.py

echo "==> [2/3] 拉取市场标的..."
$PY data/fetch_markets.py

echo "==> [3/3] 计算特征并生成 JSON..."
$PY data/compute_features.py

echo "✓ 数据更新完成。"
echo "→ 启动前端: cd frontend && npm run dev -- --host"
```

- [ ] **Step 7.2: 赋予执行权限并冒烟测试**

```bash
cd ~/Desktop/宏观监测系统
chmod +x update.sh
./update.sh
```

Expected: 3 个阶段全部 OK，最终 `data/output/` 下有 3 个 JSON。

- [ ] **Step 7.3: 写 README.md**

Create `/Users/fanshengxia/Desktop/宏观监测系统/README.md`:

```markdown
# 宏观监测系统

本地宏观数据监测网页系统，参考热力图风格呈现 28 个国内+海外宏观指标，并提供与 14 个市场标的（股指/债券收益率/资金利率）的关系分析。

## 项目结构

- `data/` — Python ETL 脚本，从 iChoice 拉取数据
- `config/indicators.yaml` — 指标元数据
- `frontend/` — Vite + React 前端
- `update.sh` — 一键数据更新

## 首次使用

```bash
# Python 依赖
pip install -r requirements.txt

# 前端依赖
cd frontend && npm install
```

## 日常使用

```bash
# 1. 更新数据
./update.sh

# 2. 启动前端
cd frontend && npm run dev -- --host

# 3. 浏览器访问 http://localhost:5173
#    局域网访问 http://<IPv4>:5173
```

## 数据源

- iChoice EMQuantAPI（东方财富 Choice 量化接口）
- 账号配置在 `data/fetch_*.py` 内

## 文档

- 设计文档: `docs/2026-05-14-design.md`
- 实施计划: `docs/2026-05-14-implementation-plan.md`
```

- [ ] **Step 7.4: Commit**

```bash
git add update.sh README.md
git commit -m "chore: update.sh一键脚本 + README"
```

---

## Task 8: Vite + React + TS + Tailwind 4 脚手架

**Files:**
- Create: `frontend/` 整个目录

- [ ] **Step 8.1: 初始化 Vite 项目**

```bash
cd ~/Desktop/宏观监测系统
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

Expected: `frontend/` 目录生成，依赖安装完成。

- [ ] **Step 8.2: 安装 Tailwind 4 + Recharts**

```bash
cd ~/Desktop/宏观监测系统/frontend
npm install -D tailwindcss @tailwindcss/vite
npm install recharts clsx class-variance-authority tailwind-merge lucide-react
```

- [ ] **Step 8.3: 配置 vite.config.ts**

Replace `/Users/fanshengxia/Desktop/宏观监测系统/frontend/vite.config.ts`:

```ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import path from 'path'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { '@': path.resolve(__dirname, './src') },
  },
  server: { host: true },
})
```

- [ ] **Step 8.4: 替换 index.css 为 Tailwind 4 引入**

Replace `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/index.css`:

```css
@import "tailwindcss";

@layer base {
  html, body, #root { height: 100%; }
  body {
    font-family: ui-sans-serif, system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: #fafafa;
    color: #111;
  }
  .tabular-nums { font-variant-numeric: tabular-nums; }
}
```

- [ ] **Step 8.5: 验证启动**

```bash
cd ~/Desktop/宏观监测系统/frontend
npm run dev
```

Expected: dev server 起在 `http://localhost:5173/`，默认 Vite 页面可见。Ctrl+C 退出。

- [ ] **Step 8.6: 复制数据 JSON 软链到 frontend/public**

```bash
cd ~/Desktop/宏观监测系统/frontend
mkdir -p public/data
ln -sf ../../../data/output/macro_heatmap.json public/data/macro_heatmap.json
ln -sf ../../../data/output/markets.json public/data/markets.json
ln -sf ../../../data/output/correlations.json public/data/correlations.json
```

- [ ] **Step 8.7: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add frontend/ -f
git commit -m "feat(frontend): vite+react+ts+tailwind4脚手架"
```

---

## Task 9: TypeScript 类型定义 + 数据加载库

**Files:**
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/lib/data.ts`
- Create: `frontend/src/lib/utils.ts`

- [ ] **Step 9.1: 写 types/index.ts**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/types/index.ts`:

```ts
export type Direction = 'positive' | 'negative' | 'bipolar';

export interface MacroSeriesPoint {
  date: string;
  value: number | null;
  zscore: number | null;
  pct: number | null;
}

export interface MacroIndicator {
  id: string;
  name: string;
  group: string;
  direction: Direction;
  unit: string;
  frequency: string;
  bipolar_center?: number | null;
  series: MacroSeriesPoint[];
}

export interface MacroHeatmapData {
  as_of: string;
  indicators: MacroIndicator[];
}

export interface MarketMeta {
  id: string;
  name: string;
  group: string;
  unit: string;
}

export interface MarketSeriesPoint {
  date: string;
  value: number;
}

export interface MarketsData {
  as_of: string;
  markets: MarketMeta[];
  series: Record<string, MarketSeriesPoint[]>;
}

export interface RollingPoint { date: string; rho: number; }
export interface LeadLagPoint { lag: number; rho: number; }

export interface CorrelationsData {
  indicators: string[];
  markets: string[];
  pearson: Record<string, Record<string, number | null>>;
  rolling: Record<string, Record<string, RollingPoint[]>>;
  leadlag: Record<string, Record<string, LeadLagPoint[]>>;
}
```

- [ ] **Step 9.2: 写 lib/utils.ts**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/lib/utils.ts`:

```ts
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function fmtNum(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined || isNaN(v)) return "—";
  return v.toFixed(digits);
}

export function fmtMonth(d: string): string {
  const [y, m] = d.split("-");
  return `${y.slice(2)}/${parseInt(m, 10)}`;
}
```

- [ ] **Step 9.3: 写 lib/data.ts**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/lib/data.ts`:

```ts
import type { MacroHeatmapData, MarketsData, CorrelationsData } from '@/types';

export async function loadMacroHeatmap(): Promise<MacroHeatmapData> {
  const res = await fetch('/data/macro_heatmap.json');
  if (!res.ok) throw new Error('failed to load macro_heatmap.json');
  return res.json();
}

export async function loadMarkets(): Promise<MarketsData> {
  const res = await fetch('/data/markets.json');
  if (!res.ok) throw new Error('failed to load markets.json');
  return res.json();
}

export async function loadCorrelations(): Promise<CorrelationsData> {
  const res = await fetch('/data/correlations.json');
  if (!res.ok) throw new Error('failed to load correlations.json');
  return res.json();
}
```

- [ ] **Step 9.4: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add frontend/src/types frontend/src/lib
git commit -m "feat(frontend): TypeScript类型与数据加载库"
```

---

## Task 10: lib/colorScale.ts — 颜色映射函数

**Files:**
- Create: `frontend/src/lib/colorScale.ts`

- [ ] **Step 10.1: 写 colorScale.ts**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/lib/colorScale.ts`:

```ts
import type { Direction } from '@/types';

/**
 * 根据 z-score 和方向返回 CSS HSL 颜色。
 * - positive: z>0 绿，z<0 红
 * - negative: z>0 红，z<0 绿
 * - bipolar: |z| 越大越红，z≈0 绿
 */
export function cellColor(
  zscore: number | null,
  direction: Direction
): { bg: string; fg: string } {
  if (zscore === null || zscore === undefined || isNaN(zscore)) {
    return { bg: '#f3f4f6', fg: '#9ca3af' };
  }
  const z = Math.max(-2.5, Math.min(2.5, zscore));
  let hue: number;
  if (direction === 'positive') {
    // -2.5→0(红), 0→60(黄), +2.5→120(绿)
    hue = 60 + (z * 24);
  } else if (direction === 'negative') {
    hue = 60 - (z * 24);
  } else {
    // bipolar: |z| 越大越红
    const az = Math.abs(z);
    hue = 120 - (az * 48);
  }
  hue = Math.max(0, Math.min(120, hue));
  const sat = 55;
  const light = 70 - Math.min(20, Math.abs(z) * 6);
  return {
    bg: `hsl(${hue}, ${sat}%, ${light}%)`,
    fg: light < 50 ? '#fff' : '#111',
  };
}
```

- [ ] **Step 10.2: Commit**

```bash
git add frontend/src/lib/colorScale.ts
git commit -m "feat(frontend): z-score颜色映射函数"
```

---

## Task 11: AppContext + Tab 容器（App.tsx）

**Files:**
- Create: `frontend/src/context/AppContext.tsx`
- Modify: `frontend/src/App.tsx`

- [ ] **Step 11.1: 写 AppContext.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/context/AppContext.tsx`:

```tsx
import { createContext, useContext, useState, type ReactNode } from 'react';

interface AppState {
  selectedIndicator: string | null;
  selectedMarket: string | null;
  activeTab: 'heatmap' | 'relation';
  timeWindow: number; // 月数
  setSelectedIndicator: (id: string | null) => void;
  setSelectedMarket: (id: string | null) => void;
  setActiveTab: (t: 'heatmap' | 'relation') => void;
  setTimeWindow: (n: number) => void;
}

const Ctx = createContext<AppState | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [selectedIndicator, setSelectedIndicator] = useState<string | null>(null);
  const [selectedMarket, setSelectedMarket] = useState<string | null>('Y10');
  const [activeTab, setActiveTab] = useState<'heatmap' | 'relation'>('heatmap');
  const [timeWindow, setTimeWindow] = useState<number>(24);

  return (
    <Ctx.Provider value={{
      selectedIndicator, selectedMarket, activeTab, timeWindow,
      setSelectedIndicator, setSelectedMarket, setActiveTab, setTimeWindow,
    }}>
      {children}
    </Ctx.Provider>
  );
}

export function useApp() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
```

- [ ] **Step 11.2: 改写 App.tsx**

Replace `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/App.tsx`:

```tsx
import { AppProvider, useApp } from '@/context/AppContext';
import MacroHeatmap from '@/components/MacroHeatmap';
import RelationPanel from '@/components/RelationPanel';
import { cn } from '@/lib/utils';

function TabButton({ value, label }: { value: 'heatmap' | 'relation'; label: string }) {
  const { activeTab, setActiveTab } = useApp();
  return (
    <button
      onClick={() => setActiveTab(value)}
      className={cn(
        "px-4 py-2 text-sm font-medium border-b-2 transition-colors",
        activeTab === value
          ? "border-blue-600 text-blue-600"
          : "border-transparent text-gray-500 hover:text-gray-700"
      )}
    >
      {label}
    </button>
  );
}

function Shell() {
  const { activeTab } = useApp();
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b bg-white px-6 py-3 flex items-center justify-between">
        <h1 className="text-lg font-semibold">宏观监测系统</h1>
        <nav className="flex gap-2">
          <TabButton value="heatmap" label="宏观热力图" />
          <TabButton value="relation" label="关系分析" />
        </nav>
      </header>
      <main className="flex-1 overflow-auto p-4">
        {activeTab === 'heatmap' ? <MacroHeatmap /> : <RelationPanel />}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <Shell />
    </AppProvider>
  );
}
```

- [ ] **Step 11.3: 创建 stub 组件占位**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/MacroHeatmap/index.tsx`:

```tsx
export default function MacroHeatmap() {
  return <div className="text-gray-500">MacroHeatmap (TODO)</div>;
}
```

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/index.tsx`:

```tsx
export default function RelationPanel() {
  return <div className="text-gray-500">RelationPanel (TODO)</div>;
}
```

- [ ] **Step 11.4: 启动并验证 Tab 切换**

```bash
cd ~/Desktop/宏观监测系统/frontend
npm run dev
```

打开 http://localhost:5173，验证两个 Tab 可切换。Ctrl+C 退出。

- [ ] **Step 11.5: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add frontend/src
git commit -m "feat(frontend): AppContext + Tab容器骨架"
```

---

## Task 12: MacroHeatmap — ColorCell + IndicatorRow

**Files:**
- Create: `frontend/src/components/MacroHeatmap/ColorCell.tsx`
- Create: `frontend/src/components/MacroHeatmap/IndicatorRow.tsx`

- [ ] **Step 12.1: 写 ColorCell.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/MacroHeatmap/ColorCell.tsx`:

```tsx
import type { MacroSeriesPoint, Direction } from '@/types';
import { cellColor } from '@/lib/colorScale';
import { fmtNum } from '@/lib/utils';

interface Props {
  point: MacroSeriesPoint | null;
  direction: Direction;
}

export default function ColorCell({ point, direction }: Props) {
  if (!point || point.value === null) {
    return <td className="px-1 py-1 text-center text-gray-300 bg-gray-50 text-xs">—</td>;
  }
  const { bg, fg } = cellColor(point.zscore, direction);
  return (
    <td
      className="px-1 py-1 text-center text-xs tabular-nums border-r border-white"
      style={{ background: bg, color: fg }}
      title={`${point.date}\nvalue: ${fmtNum(point.value)}\nz: ${fmtNum(point.zscore)}\npct: ${fmtNum(point.pct ? point.pct * 100 : null, 0)}%`}
    >
      {fmtNum(point.value)}
    </td>
  );
}
```

- [ ] **Step 12.2: 写 IndicatorRow.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/MacroHeatmap/IndicatorRow.tsx`:

```tsx
import type { MacroIndicator } from '@/types';
import ColorCell from './ColorCell';
import { useApp } from '@/context/AppContext';

interface Props {
  indicator: MacroIndicator;
  dateColumns: string[]; // YYYY-MM-DD 月末日期数组
}

export default function IndicatorRow({ indicator, dateColumns }: Props) {
  const { setSelectedIndicator, setActiveTab } = useApp();
  const map = new Map(indicator.series.map(p => [p.date, p]));

  const handleClick = () => {
    setSelectedIndicator(indicator.id);
    setActiveTab('relation');
  };

  return (
    <tr className="hover:bg-blue-50/50">
      <td
        onClick={handleClick}
        className="sticky left-0 z-10 bg-white border-r px-2 py-1 text-xs whitespace-nowrap cursor-pointer hover:text-blue-600 hover:underline"
      >
        {indicator.name}
      </td>
      {dateColumns.map(d => (
        <ColorCell
          key={d}
          point={map.get(d) ?? null}
          direction={indicator.direction}
        />
      ))}
    </tr>
  );
}
```

- [ ] **Step 12.3: Commit**

```bash
git add frontend/src/components/MacroHeatmap
git commit -m "feat(heatmap): ColorCell与IndicatorRow组件"
```

---

## Task 13: MacroHeatmap — TimeRangePicker + 主组件

**Files:**
- Create: `frontend/src/components/MacroHeatmap/TimeRangePicker.tsx`
- Modify: `frontend/src/components/MacroHeatmap/index.tsx`

- [ ] **Step 13.1: 写 TimeRangePicker.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/MacroHeatmap/TimeRangePicker.tsx`:

```tsx
import { useApp } from '@/context/AppContext';
import { cn } from '@/lib/utils';

const OPTIONS = [
  { label: '12月', value: 12 },
  { label: '24月', value: 24 },
  { label: '36月', value: 36 },
  { label: '60月', value: 60 },
];

export default function TimeRangePicker() {
  const { timeWindow, setTimeWindow } = useApp();
  return (
    <div className="flex gap-1 items-center">
      <span className="text-xs text-gray-500">时间窗口：</span>
      {OPTIONS.map(o => (
        <button
          key={o.value}
          onClick={() => setTimeWindow(o.value)}
          className={cn(
            "px-3 py-1 text-xs rounded border",
            timeWindow === o.value
              ? "bg-blue-600 text-white border-blue-600"
              : "bg-white text-gray-600 border-gray-300 hover:bg-gray-50"
          )}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}
```

- [ ] **Step 13.2: 改写 MacroHeatmap/index.tsx**

Replace `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/MacroHeatmap/index.tsx`:

```tsx
import { Fragment, useEffect, useState, useMemo } from 'react';
import { loadMacroHeatmap } from '@/lib/data';
import type { MacroHeatmapData } from '@/types';
import { useApp } from '@/context/AppContext';
import { fmtMonth } from '@/lib/utils';
import IndicatorRow from './IndicatorRow';
import TimeRangePicker from './TimeRangePicker';

export default function MacroHeatmap() {
  const { timeWindow } = useApp();
  const [data, setData] = useState<MacroHeatmapData | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    loadMacroHeatmap().then(setData).catch(e => setErr(String(e)));
  }, []);

  const dateColumns = useMemo(() => {
    if (!data) return [] as string[];
    // 取所有指标 series 的日期并集，去重后排序，取末尾 timeWindow 个
    const set = new Set<string>();
    data.indicators.forEach(ind => ind.series.forEach(p => set.add(p.date)));
    return Array.from(set).sort().slice(-timeWindow);
  }, [data, timeWindow]);

  const grouped = useMemo(() => {
    if (!data) return [] as { group: string; items: typeof data.indicators }[];
    const order: string[] = [];
    const map = new Map<string, typeof data.indicators>();
    data.indicators.forEach(ind => {
      if (!map.has(ind.group)) { map.set(ind.group, []); order.push(ind.group); }
      map.get(ind.group)!.push(ind);
    });
    return order.map(g => ({ group: g, items: map.get(g)! }));
  }, [data]);

  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!data) return <div className="text-gray-500 text-sm">加载中...</div>;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="font-semibold">宏观数据跟踪 · 截至 {data.as_of}</h2>
        <TimeRangePicker />
      </div>

      <div className="overflow-auto bg-white border rounded">
        <table className="text-xs tabular-nums">
          <thead className="sticky top-0 bg-gray-50 z-20">
            <tr>
              <th className="sticky left-0 bg-gray-50 z-30 px-2 py-1 text-left border-r">指标</th>
              {dateColumns.map(d => (
                <th key={d} className="px-1 py-1 text-center font-normal text-gray-600 min-w-[44px]">
                  {fmtMonth(d)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {grouped.map(({ group, items }) => (
              <Fragment key={group}>
                <tr className="bg-gray-100">
                  <td colSpan={dateColumns.length + 1} className="px-2 py-1 text-xs font-semibold text-gray-700">
                    {group}
                  </td>
                </tr>
                {items.map(ind => (
                  <IndicatorRow key={ind.id} indicator={ind} dateColumns={dateColumns} />
                ))}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
```

- [ ] **Step 13.3: 启动并验证**

```bash
cd ~/Desktop/宏观监测系统/frontend
npm run dev
```

打开 http://localhost:5173 → 默认 Tab 应显示热力图，可切换时间窗口。Ctrl+C 退出。

- [ ] **Step 13.4: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add frontend/src/components/MacroHeatmap
git commit -m "feat(heatmap): 热力图主组件 + 时间窗口切换"
```

---

## Task 14: RelationPanel — IndicatorPicker + MarketPicker

**Files:**
- Create: `frontend/src/components/RelationPanel/IndicatorPicker.tsx`
- Create: `frontend/src/components/RelationPanel/MarketPicker.tsx`

- [ ] **Step 14.1: 写 IndicatorPicker.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/IndicatorPicker.tsx`:

```tsx
import type { MacroIndicator } from '@/types';
import { useApp } from '@/context/AppContext';

interface Props { indicators: MacroIndicator[]; }

export default function IndicatorPicker({ indicators }: Props) {
  const { selectedIndicator, setSelectedIndicator } = useApp();
  return (
    <div className="flex items-center gap-2">
      <label className="text-xs text-gray-500">宏观指标:</label>
      <select
        className="text-sm border rounded px-2 py-1 min-w-[180px]"
        value={selectedIndicator ?? ''}
        onChange={e => setSelectedIndicator(e.target.value || null)}
      >
        <option value="">-- 选择 --</option>
        {indicators.map(ind => (
          <option key={ind.id} value={ind.id}>
            [{ind.group}] {ind.name}
          </option>
        ))}
      </select>
    </div>
  );
}
```

- [ ] **Step 14.2: 写 MarketPicker.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/MarketPicker.tsx`:

```tsx
import type { MarketMeta } from '@/types';
import { useApp } from '@/context/AppContext';

interface Props { markets: MarketMeta[]; }

export default function MarketPicker({ markets }: Props) {
  const { selectedMarket, setSelectedMarket } = useApp();
  return (
    <div className="flex items-center gap-2">
      <label className="text-xs text-gray-500">市场标的:</label>
      <select
        className="text-sm border rounded px-2 py-1 min-w-[180px]"
        value={selectedMarket ?? ''}
        onChange={e => setSelectedMarket(e.target.value || null)}
      >
        <option value="">-- 选择 --</option>
        {markets.map(m => (
          <option key={m.id} value={m.id}>
            [{m.group}] {m.name}
          </option>
        ))}
      </select>
    </div>
  );
}
```

- [ ] **Step 14.3: Commit**

```bash
git add frontend/src/components/RelationPanel
git commit -m "feat(relation): IndicatorPicker与MarketPicker"
```

---

## Task 15: RelationPanel — DualAxisChart 双轴折线图

**Files:**
- Create: `frontend/src/components/RelationPanel/DualAxisChart.tsx`

- [ ] **Step 15.1: 写 DualAxisChart.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/DualAxisChart.tsx`:

```tsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { MacroIndicator, MarketSeriesPoint } from '@/types';
import { fmtNum, fmtMonth } from '@/lib/utils';

interface Props {
  indicator: MacroIndicator;
  marketName: string;
  marketSeries: MarketSeriesPoint[];
}

export default function DualAxisChart({ indicator, marketName, marketSeries }: Props) {
  // 合并：以宏观指标的日期为骨架（月度），market 按月末降频映射
  const marketMonthly = new Map<string, number>();
  marketSeries.forEach(p => {
    // 简单处理：用 date 字符串末尾日期作为 key，但因频率差异，取月份键 YYYY-MM
    const ym = p.date.slice(0, 7);
    // 后面记录覆盖前面，即同月末值
    marketMonthly.set(ym, p.value);
  });

  const merged = indicator.series.map(p => ({
    date: p.date,
    macro: p.value,
    market: marketMonthly.get(p.date.slice(0, 7)) ?? null,
  }));

  return (
    <div className="h-[320px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">
        {indicator.name} vs {marketName}
      </div>
      <ResponsiveContainer width="100%" height="92%">
        <LineChart data={merged} margin={{ top: 6, right: 40, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis
            dataKey="date"
            tickFormatter={fmtMonth}
            interval="preserveStartEnd"
            minTickGap={28}
            style={{ fontSize: 10 }}
          />
          <YAxis yAxisId="left" stroke="#d62728" style={{ fontSize: 10 }} />
          <YAxis yAxisId="right" orientation="right" stroke="#1f77b4" style={{ fontSize: 10 }} />
          <Tooltip
            formatter={(v: number) => fmtNum(v)}
            labelFormatter={(d) => d}
          />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Line yAxisId="left" type="monotone" dataKey="macro" name={indicator.name}
                stroke="#d62728" dot={false} strokeWidth={1.5} />
          <Line yAxisId="right" type="monotone" dataKey="market" name={marketName}
                stroke="#1f77b4" dot={false} strokeWidth={1.5} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
```

- [ ] **Step 15.2: Commit**

```bash
git add frontend/src/components/RelationPanel/DualAxisChart.tsx
git commit -m "feat(relation): 双轴折线图组件"
```

---

## Task 16: RelationPanel — MiniHeatmap 侧边相关性

**Files:**
- Create: `frontend/src/components/RelationPanel/MiniHeatmap.tsx`

- [ ] **Step 16.1: 写 MiniHeatmap.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/MiniHeatmap.tsx`:

```tsx
import type { MarketMeta } from '@/types';
import { useApp } from '@/context/AppContext';
import { fmtNum } from '@/lib/utils';

interface Props {
  indicatorId: string;
  pearsonRow: Record<string, number | null>;
  markets: MarketMeta[];
}

function barColor(rho: number | null): string {
  if (rho === null) return '#e5e7eb';
  const v = Math.max(-1, Math.min(1, rho));
  const hue = v >= 0 ? 220 : 0;
  const alpha = Math.abs(v).toFixed(2);
  return `hsla(${hue}, 75%, 55%, ${alpha})`;
}

export default function MiniHeatmap({ indicatorId, pearsonRow, markets }: Props) {
  const { selectedMarket, setSelectedMarket } = useApp();
  const sorted = [...markets].sort((a, b) => {
    const va = pearsonRow[a.id] ?? -2;
    const vb = pearsonRow[b.id] ?? -2;
    return Math.abs(vb) - Math.abs(va);
  });

  return (
    <div className="bg-white border rounded p-2 text-xs">
      <div className="font-semibold mb-1">与各市场标的相关性</div>
      <div className="text-[10px] text-gray-500 mb-2">指标 {indicatorId}，按 |ρ| 排序</div>
      <ul className="space-y-0.5">
        {sorted.map(m => {
          const rho = pearsonRow[m.id];
          const active = selectedMarket === m.id;
          const w = rho !== null ? Math.abs(rho) * 100 : 0;
          return (
            <li
              key={m.id}
              onClick={() => setSelectedMarket(m.id)}
              className={`relative cursor-pointer px-1 py-0.5 rounded hover:bg-gray-100 ${active ? 'bg-yellow-50 ring-1 ring-yellow-400' : ''}`}
            >
              <div className="flex items-center justify-between">
                <span className="text-gray-700">{m.name}</span>
                <span className="tabular-nums">{rho !== null ? fmtNum(rho) : '—'}</span>
              </div>
              <div className="h-1 rounded overflow-hidden bg-gray-100">
                <div style={{ width: `${w}%`, background: barColor(rho ?? null), height: '100%' }} />
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
```

- [ ] **Step 16.2: Commit**

```bash
git add frontend/src/components/RelationPanel/MiniHeatmap.tsx
git commit -m "feat(relation): 侧边相关性mini条形图"
```

---

## Task 17: RelationPanel — RollingCorrChart + LeadLagBar

**Files:**
- Create: `frontend/src/components/RelationPanel/RollingCorrChart.tsx`
- Create: `frontend/src/components/RelationPanel/LeadLagBar.tsx`

- [ ] **Step 17.1: 写 RollingCorrChart.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/RollingCorrChart.tsx`:

```tsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, ResponsiveContainer } from 'recharts';
import type { RollingPoint } from '@/types';
import { fmtNum, fmtMonth } from '@/lib/utils';

interface Props { data: RollingPoint[]; }

export default function RollingCorrChart({ data }: Props) {
  return (
    <div className="h-[200px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">24M 滚动相关性</div>
      <ResponsiveContainer width="100%" height="88%">
        <LineChart data={data} margin={{ top: 4, right: 20, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="date" tickFormatter={fmtMonth} minTickGap={28} style={{ fontSize: 10 }} />
          <YAxis domain={[-1, 1]} style={{ fontSize: 10 }} />
          <Tooltip formatter={(v: number) => fmtNum(v)} />
          <ReferenceLine y={0} stroke="#999" />
          <Line type="monotone" dataKey="rho" stroke="#9333ea" strokeWidth={1.5} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
```

- [ ] **Step 17.2: 写 LeadLagBar.tsx**

Create `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/LeadLagBar.tsx`:

```tsx
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, Cell, ResponsiveContainer } from 'recharts';
import type { LeadLagPoint } from '@/types';
import { fmtNum } from '@/lib/utils';

interface Props { data: LeadLagPoint[]; }

export default function LeadLagBar({ data }: Props) {
  if (!data || data.length === 0) {
    return <div className="h-[200px] bg-white border rounded p-2 text-xs text-gray-400">无数据</div>;
  }
  const best = data.reduce((acc, p) => Math.abs(p.rho) > Math.abs(acc.rho) ? p : acc, data[0]);

  return (
    <div className="h-[200px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">
        Lead-Lag 互相关（lag&gt;0：宏观领先市场；最佳 lag={best.lag}，ρ={fmtNum(best.rho)}）
      </div>
      <ResponsiveContainer width="100%" height="84%">
        <BarChart data={data} margin={{ top: 4, right: 20, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="lag" style={{ fontSize: 10 }} />
          <YAxis style={{ fontSize: 10 }} />
          <Tooltip formatter={(v: number) => fmtNum(v)} />
          <ReferenceLine y={0} stroke="#999" />
          <ReferenceLine x={0} stroke="#999" strokeDasharray="2 2" />
          <Bar dataKey="rho">
            {data.map((p, i) => (
              <Cell key={i} fill={p.lag === best.lag ? '#f59e0b' : (p.lag < 0 ? '#1f77b4' : '#d62728')} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
```

- [ ] **Step 17.3: Commit**

```bash
git add frontend/src/components/RelationPanel
git commit -m "feat(relation): RollingCorr与LeadLag图组件"
```

---

## Task 18: RelationPanel 主组件整合

**Files:**
- Modify: `frontend/src/components/RelationPanel/index.tsx`

- [ ] **Step 18.1: 改写 RelationPanel/index.tsx**

Replace `/Users/fanshengxia/Desktop/宏观监测系统/frontend/src/components/RelationPanel/index.tsx`:

```tsx
import { useEffect, useState, useMemo } from 'react';
import { loadMacroHeatmap, loadMarkets, loadCorrelations } from '@/lib/data';
import type { MacroHeatmapData, MarketsData, CorrelationsData } from '@/types';
import { useApp } from '@/context/AppContext';
import IndicatorPicker from './IndicatorPicker';
import MarketPicker from './MarketPicker';
import DualAxisChart from './DualAxisChart';
import MiniHeatmap from './MiniHeatmap';
import RollingCorrChart from './RollingCorrChart';
import LeadLagBar from './LeadLagBar';

export default function RelationPanel() {
  const { selectedIndicator, selectedMarket } = useApp();
  const [macro, setMacro] = useState<MacroHeatmapData | null>(null);
  const [markets, setMarkets] = useState<MarketsData | null>(null);
  const [corr, setCorr] = useState<CorrelationsData | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([loadMacroHeatmap(), loadMarkets(), loadCorrelations()])
      .then(([m, mk, c]) => { setMacro(m); setMarkets(mk); setCorr(c); })
      .catch(e => setErr(String(e)));
  }, []);

  const indicator = useMemo(
    () => macro?.indicators.find(i => i.id === selectedIndicator) ?? null,
    [macro, selectedIndicator]
  );
  const marketMeta = useMemo(
    () => markets?.markets.find(m => m.id === selectedMarket) ?? null,
    [markets, selectedMarket]
  );

  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!macro || !markets || !corr) return <div className="text-gray-500 text-sm">加载中...</div>;

  return (
    <div className="space-y-3">
      <div className="bg-white border rounded p-3 flex flex-wrap gap-4 items-center">
        <IndicatorPicker indicators={macro.indicators} />
        <MarketPicker markets={markets.markets} />
      </div>

      {!indicator ? (
        <div className="text-gray-500 text-sm p-6 text-center bg-white border rounded">
          请先选择一个宏观指标
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_300px] gap-3">
          <div className="space-y-3">
            {marketMeta && (
              <DualAxisChart
                indicator={indicator}
                marketName={marketMeta.name}
                marketSeries={markets.series[marketMeta.id] ?? []}
              />
            )}
            {selectedMarket && (
              <RollingCorrChart data={corr.rolling[indicator.id]?.[selectedMarket] ?? []} />
            )}
            {selectedMarket && (
              <LeadLagBar data={corr.leadlag[indicator.id]?.[selectedMarket] ?? []} />
            )}
          </div>
          <MiniHeatmap
            indicatorId={indicator.id}
            pearsonRow={corr.pearson[indicator.id] ?? {}}
            markets={markets.markets}
          />
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 18.2: 启动并验证**

```bash
cd ~/Desktop/宏观监测系统/frontend
npm run dev
```

打开 http://localhost:5173，Tab1 看热力图，**点击任意指标行的名称** → 跳到 Tab2 → 自动选中该指标。切换市场标的，三张子图与侧边 mini 热图都应该刷新。Ctrl+C 退出。

- [ ] **Step 18.3: Commit**

```bash
cd ~/Desktop/宏观监测系统
git add frontend/src/components/RelationPanel/index.tsx
git commit -m "feat(relation): 主组件整合 - 三图+侧边热力图"
```

---

## Task 19: 端到端冒烟测试与 README 收尾

**Files:**
- Modify: `README.md`

- [ ] **Step 19.1: 端到端流程测试**

```bash
cd ~/Desktop/宏观监测系统
./update.sh                                    # 数据更新
cd frontend && npm run dev -- --host           # 启动前端
```

打开浏览器 http://localhost:5173，逐项验证：

- [ ] Tab1 热力图 28 个指标按分组排列，最右侧月份与今天最近月度发布对齐
- [ ] 颜色方向：GDP/PMI 正常值偏绿、PPI 负值偏红、美国 CPI 高位红色
- [ ] 时间窗口切换 12/24/36/60 正常
- [ ] 点击任一指标名称 → 跳到 Tab2 且自动选中
- [ ] Tab2 双轴图、滚动相关、lead-lag、侧边 mini 都显示
- [ ] 切换市场标的，三图刷新

- [ ] **Step 19.2: 补全 README**

Edit `/Users/fanshengxia/Desktop/宏观监测系统/README.md`，在末尾追加：

```markdown
## 数据更新频率

- 国内宏观月度数据通常在每月 10-20 日发布
- GDP 季度数据在季度末后约 20 天发布
- 海外数据（美国 CPI、非农、PMI）一般月初/月中发布
- **建议**：每月 20 日运行一次 `./update.sh`

## 已知限制

- 海外指标代码（US_CPI / US_PPI / US_nonfarm 等）可能与 iChoice 实际代码不完全一致，运行 `fetch_macro.py` 时会 SKIP 失败的指标。如需修复，编辑 `config/indicators.yaml` 替换 `code:` 字段
- iChoice 账号同时只允许一个登录会话，运行 ETL 时确保桌面 iChoice 客户端已退出
- 前端目前为桌面端布局，未做移动端适配

## 项目文档

- 设计文档: [docs/2026-05-14-design.md](docs/2026-05-14-design.md)
- 实施计划: [docs/2026-05-14-implementation-plan.md](docs/2026-05-14-implementation-plan.md)
```

- [ ] **Step 19.3: Commit**

```bash
git add README.md
git commit -m "docs: 补全README - 更新频率与已知限制"
```

---

## 收尾验收清单（对照 spec §10）

- [x] `update.sh` 一键产出 3 个 JSON
- [x] 前端 Tab1 复刻参考图风格热力图（28 指标 × 24 月默认窗口）
- [x] 颜色方向区分 顺/逆/双向 三种
- [x] 点击宏观指标行 → 跳转 Tab2 并预选
- [x] 关系分析面板可切换 14 个市场标的
- [x] 三张子图（双轴 / 滚动 / lead-lag）正确显示
- [x] README 写清楚日常更新和启动命令

---

## 风险登记

| 风险 | 缓解措施 |
|------|---------|
| iChoice 部分海外/利率指标代码失效 | `fetch_macro.py` / `fetch_markets.py` 用 SKIP+WARN 容错，不阻塞构建 |
| iChoice 重复登录冲突 | 在 README 注明运行前关闭桌面客户端 |
| 28×60 = 1680 cells 渲染卡顿 | 用 `<table>` + tabular-nums + 不引入虚拟滚动；测试 60 月窗口仍流畅 |
| 颜色方向 (direction) 配置错误 | YAML 显式配置，运行时不修改；如发现错误编辑 yaml 重跑 |
| Y 轴双轴缩放对比失真 | Recharts 默认自动缩放；若需固定可在 DualAxisChart 加 domain prop |

---

**Plan complete. 总共 19 个 task。**
