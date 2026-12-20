import os
import time
import requests
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "SolanaStakingCIP/1.0"})


def fetch_defillama_pools():
    pools = {
        "jitosol": "0e7d0722-9054-4907-8593-567b353c0900",
        "bnsol": "9e709e57-84eb-496b-82ce-2e8f6a17db1b",
        "msol": "b3f93865-5ec8-4662-90a0-11808e0aa2bd",
        "kamino_sol": "525b2dab-ea6a-4cbc-a07f-84ce561d1f83",
        "save_usdc": "dde4c16c-504d-470b-9404-006287ce0906",
        "jup_usdc": "d783c8df-e2ed-44b4-8317-161ccc1b5f06",
    }
    for name, pid in pools.items():
        r = S.get(f"https://yields.llama.fi/chart/{pid}", timeout=20)
        if r.status_code == 200:
            df = pd.DataFrame(r.json().get("data", []))
            if not df.empty:
                df["date"] = pd.to_datetime(df["timestamp"], utc=True).dt.strftime("%Y-%m-%d")
                df.to_csv(os.path.join(RAW_DIR, f"dl_{name}.csv"), index=False)
                print(f"[OK] dl_{name}.csv: {len(df)} rows ({df['date'].min()} to {df['date'].max()})")
        else:
            print(f"[WARN] dl_{name}: HTTP {r.status_code}")
        time.sleep(0.15)


def fetch_binance_funding_paginated(url, symbol, out_name, pages=4):
    all_rows = []
    end_time = None
    for _ in range(pages):
        params = {"symbol": symbol, "limit": 1000}
        if end_time:
            params["endTime"] = end_time
        r = S.get(url, params=params, timeout=15)
        if r.status_code != 200 or not r.json():
            break
        data = r.json()
        all_rows.extend(data)
        earliest = min(int(x["fundingTime"]) for x in data)
        end_time = earliest - 1
        time.sleep(0.15)
    df = pd.DataFrame(all_rows)
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["fundingTime"], unit="ms", utc=True)
        df["fundingRate"] = df["fundingRate"].astype(float)
        df = df.drop_duplicates(subset=["timestamp"]).sort_values("timestamp")
        df.to_csv(os.path.join(RAW_DIR, out_name), index=False)
        print(f"[OK] {out_name}: {len(df)} rows ({df['timestamp'].min()} to {df['timestamp'].max()})")


def fetch_klines(url, symbol, interval, limit, out_name):
    r = S.get(url, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=15)
    if r.status_code == 200 and isinstance(r.json(), list):
        cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "taker_buy_base", "taker_buy_quote", "ignore"]
        df = pd.DataFrame(r.json(), columns=cols)
        df["timestamp"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
        for c in ["open", "high", "low", "close", "volume"]:
            df[c] = df[c].astype(float)
        df.to_csv(os.path.join(RAW_DIR, out_name), index=False)
        print(f"[OK] {out_name}: {len(df)} rows ({df['timestamp'].min().strftime('%Y-%m-%d')} to {df['timestamp'].max().strftime('%Y-%m-%d')})")


def fetch_bybit_sol_funding(pages=10):
    all_rows = []
    end_time = None
    for _ in range(pages):
        params = {"category": "linear", "symbol": "SOLUSDT", "limit": 200}
        if end_time:
            params["endTime"] = end_time
        r = S.get("https://api.bybit.com/v5/market/funding/history", params=params, timeout=15)
        if r.status_code != 200 or r.json().get("retCode") != 0:
            break
        rows = r.json()["result"]["list"]
        if not rows:
            break
        all_rows.extend(rows)
        earliest = min(int(x["fundingRateTimestamp"]) for x in rows)
        end_time = earliest - 1
        time.sleep(0.15)
    df = pd.DataFrame(all_rows)
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["fundingRateTimestamp"].astype(int), unit="ms", utc=True)
        df["fundingRate"] = df["fundingRate"].astype(float)
        df = df.drop_duplicates(subset=["timestamp"]).sort_values("timestamp")
        df.to_csv(os.path.join(RAW_DIR, "bybit_solusdt_funding.csv"), index=False)
        print(f"[OK] bybit_solusdt_funding.csv: {len(df)} rows ({df['timestamp'].min()} to {df['timestamp'].max()})")


def fetch_irx():
    r = S.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX", params={"range": "2y", "interval": "1d"}, timeout=15)
    if r.status_code == 200:
        res = r.json()["chart"]["result"][0]
        ts = res["timestamp"]
        cl = res["indicators"]["quote"][0]["close"]
        df = pd.DataFrame({
            "date": pd.to_datetime(ts, unit="s", utc=True).strftime("%Y-%m-%d"),
            "irx_pct": cl,
        }).dropna()
        df.to_csv(os.path.join(RAW_DIR, "us_tbill_irx_1d.csv"), index=False)
        print(f"[OK] us_tbill_irx_1d.csv: {len(df)} rows ({df['date'].min()} to {df['date'].max()})")


def fetch_solana_and_jito_snapshots():
    # Live institutional snapshots for documentation
    r_inf = S.post("https://api.mainnet-beta.solana.com", json={"jsonrpc": "2.0", "id": 1, "method": "getInflationRate"}, timeout=15)
    r_ep = S.post("https://api.mainnet-beta.solana.com", json={"jsonrpc": "2.0", "id": 1, "method": "getEpochInfo"}, timeout=15)
    r_mev = S.get("https://kobe.mainnet.jito.network/api/v1/mev_rewards", timeout=15)
    r_jstats = S.get("https://kobe.mainnet.jito.network/api/v1/stake_pool_stats", timeout=15)
    r_mar = S.get("https://api.marinade.finance/msol/apy/1y", timeout=15)

    meta = {
        "inflation": r_inf.json().get("result") if r_inf.status_code == 200 else None,
        "epoch": r_ep.json().get("result") if r_ep.status_code == 200 else None,
        "jito_mev_latest": r_mev.json() if r_mev.status_code == 200 else None,
        "marinade_1y": r_mar.json() if r_mar.status_code == 200 else None,
        "jito_pool_apy_latest": r_jstats.json().get("apy", [])[-1] if r_jstats.status_code == 200 else None,
    }
    pd.Series(meta).to_json(os.path.join(RAW_DIR, "solana_protocol_snapshots.json"))
    print("[OK] solana_protocol_snapshots.json saved")


if __name__ == "__main__":
    fetch_defillama_pools()
    fetch_binance_funding_paginated("https://fapi.binance.com/fapi/v1/fundingRate", "SOLUSDT", "binance_solusdt_funding.csv", pages=3)
    fetch_binance_funding_paginated("https://dapi.binance.com/dapi/v1/fundingRate", "SOLUSD_PERP", "binance_solusd_perp_funding.csv", pages=3)
    fetch_bybit_sol_funding(pages=10)
    fetch_klines("https://api.binance.com/api/v3/klines", "SOLUSDT", "1d", 1000, "binance_spot_solusdt_1d.csv")
    fetch_klines("https://api.binance.com/api/v3/klines", "BNSOLSOL", "1d", 1000, "binance_spot_bnsolsol_1d.csv")
    fetch_klines("https://dapi.binance.com/dapi/v1/klines", "SOLUSD_261225", "1d", 500, "binance_coinm_solusd_261225_1d.csv")
    fetch_klines("https://dapi.binance.com/dapi/v1/klines", "SOLUSD_270326", "1d", 500, "binance_coinm_solusd_270326_1d.csv")
    fetch_irx()
    fetch_solana_and_jito_snapshots()
