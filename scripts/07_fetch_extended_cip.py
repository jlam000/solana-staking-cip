"""Fetch extended multi-year funding, macro T-bill, dated Coin-M futures, and 1h klines for Paper #3.

Saves new raw files under data/raw/ while leaving baseline raw CSVs untouched so
existing baseline invariants in tests/test_cip_invariants.py remain reproducible.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "SolanaStakingCIP/2.0"})


def fetch_binance_funding_full(url: str, symbol: str, out_name: str, min_date: str = "2024-03-01") -> None:
    min_ms = int(pd.Timestamp(min_date, tz="UTC").timestamp() * 1000)
    all_rows = []
    end_time = int(pd.Timestamp("2026-12-21", tz="UTC").timestamp() * 1000)
    for _ in range(12):
        r = S.get(url, params={"symbol": symbol, "limit": 1000, "endTime": end_time}, timeout=20)
        if r.status_code != 200 or not r.json():
            break
        batch = r.json()
        all_rows.extend(batch)
        earliest = min(int(x["fundingTime"]) for x in batch)
        if earliest <= min_ms:
            break
        if end_time is not None and earliest >= end_time:
            break
        end_time = earliest - 1
        time.sleep(0.12)
    df = pd.DataFrame(all_rows)
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["fundingTime"], unit="ms", utc=True)
        df["fundingRate"] = df["fundingRate"].astype(float)
        df = df[df["timestamp"] >= pd.Timestamp(min_date, tz="UTC")].drop_duplicates("timestamp").sort_values("timestamp")
        df.to_csv(RAW_DIR / out_name, index=False)
        print(f"[OK] {out_name}: {len(df)} rows ({df['timestamp'].min()} -> {df['timestamp'].max()})")


def fetch_irx_5y() -> None:
    r = S.get(
        "https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX",
        params={"range": "5y", "interval": "1d"},
        timeout=20,
    )
    if r.status_code == 200:
        res = r.json()["chart"]["result"][0]
        df = pd.DataFrame({
            "date": pd.to_datetime(res["timestamp"], unit="s", utc=True).strftime("%Y-%m-%d"),
            "irx_pct": res["indicators"]["quote"][0]["close"],
        }).dropna()
        df = df[(df["date"] >= "2024-03-01") & (df["date"] <= "2026-12-21")]
        df.to_csv(RAW_DIR / "us_tbill_irx_full_1d.csv", index=False)
        print(f"[OK] us_tbill_irx_full_1d.csv: {len(df)} rows ({df['date'].min()} -> {df['date'].max()})")
    else:
        print(f"[WARN] ^IRX 5y HTTP {r.status_code}")


def fetch_spot_klines_1h(symbol: str, out_name: str, start_date: str = "2025-02-26", end_date: str = "2026-12-21") -> None:
    start_ms = int(pd.Timestamp(start_date, tz="UTC").timestamp() * 1000)
    end_ms = int(pd.Timestamp(end_date, tz="UTC").timestamp() * 1000)
    all_rows = []
    cur = start_ms
    cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "taker_buy_base", "taker_buy_quote", "ignore"]
    for _ in range(30):
        r = S.get(
            "https://api.binance.com/api/v3/klines",
            params={"symbol": symbol, "interval": "1h", "startTime": cur, "endTime": end_ms, "limit": 1000},
            timeout=20,
        )
        if r.status_code != 200 or not r.json():
            break
        batch = r.json()
        all_rows.extend(batch)
        last_open = int(batch[-1][0])
        if last_open >= end_ms or len(batch) < 1000:
            break
        cur = last_open + 3600 * 1000
        time.sleep(0.10)
    if all_rows:
        df = pd.DataFrame(all_rows, columns=cols)
        df["timestamp"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
        for c in ["open", "high", "low", "close", "volume", "quote_volume"]:
            df[c] = df[c].astype(float)
        df = df.drop_duplicates("timestamp").sort_values("timestamp")
        df[["timestamp", "open", "high", "low", "close", "volume", "quote_volume", "trades"]].to_csv(RAW_DIR / out_name, index=False)
        print(f"[OK] {out_name}: {len(df)} bars ({df['timestamp'].min()} -> {df['timestamp'].max()})")


def probe_extra_coinm_quarterlies() -> None:
    # Check Binance COIN-M SOLUSD quarterly contracts (expired or active)
    candidates = [
        "SOLUSD_240628", "SOLUSD_240927", "SOLUSD_241227",
        "SOLUSD_250328", "SOLUSD_250627", "SOLUSD_250926", "SOLUSD_251226",
        "SOLUSD_260327", "SOLUSD_260626", "SOLUSD_260925",
    ]
    found = []
    for sym in candidates:
        r = S.get(
            "https://dapi.binance.com/dapi/v1/klines",
            params={"symbol": sym, "interval": "1d", "limit": 500},
            timeout=15,
        )
        if r.status_code == 200 and isinstance(r.json(), list) and len(r.json()) > 0:
            cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "taker_buy_base", "taker_buy_quote", "ignore"]
            df = pd.DataFrame(r.json(), columns=cols)
            df["timestamp"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
            for c in ["open", "high", "low", "close", "volume"]:
                df[c] = df[c].astype(float)
            fn = RAW_DIR / f"binance_coinm_{sym.lower()}_1d.csv"
            df.to_csv(fn, index=False)
            found.append((sym, len(df)))
            print(f"[OK] Extra COIN-M {sym}: {len(df)} rows")
        time.sleep(0.08)
    if not found:
        print("[INFO] No expired Binance COIN-M quarterly klines returned (exchange prunes settled delivery symbols).")

    # Also check Bybit COIN-M / linear dated SOL futures if any exist
    r2 = S.get("https://api.bybit.com/v5/market/instruments-info", params={"category": "linear", "baseCoin": "SOL"}, timeout=15)
    if r2.status_code == 200 and r2.json().get("retCode") == 0:
        syms = [x["symbol"] for x in r2.json()["result"]["list"] if x.get("contractType") != "LinearPerpetual"]
        print("[INFO] Bybit non-perp SOL contracts:", syms)


def main() -> None:
    fetch_binance_funding_full("https://fapi.binance.com/fapi/v1/fundingRate", "SOLUSDT", "binance_solusdt_funding_full.csv")
    fetch_binance_funding_full("https://dapi.binance.com/dapi/v1/fundingRate", "SOLUSD_PERP", "binance_solusd_perp_funding_full.csv")
    fetch_irx_5y()
    fetch_spot_klines_1h("BNSOLSOL", "binance_spot_bnsolsol_1h.csv", start_date="2025-02-26", end_date="2026-12-21")
    fetch_spot_klines_1h("SOLUSDT", "binance_spot_solusdt_1h.csv", start_date="2025-02-26", end_date="2026-12-21")
    probe_extra_coinm_quarterlies()


if __name__ == "__main__":
    main()
