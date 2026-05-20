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

    user = os.environ.get("ICHOICE_USERNAME")
    pwd = os.environ.get("ICHOICE_PASSWORD")
    if not user or not pwd:
        print("Missing ICHOICE_USERNAME / ICHOICE_PASSWORD env vars. See .env.example.")
        sys.exit(1)
    r = c.start(f"UserName={user},Password={pwd},ForceLogin=1")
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
