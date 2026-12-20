import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
PROC_DIR = os.path.join(ROOT, "data", "processed")
os.makedirs(PROC_DIR, exist_ok=True)


def load_dl(name, col_out):
    df = pd.read_csv(os.path.join(RAW_DIR, f"dl_{name}.csv"))
    df["date"] = pd.to_datetime(df["date"], utc=True)
    # Use apy (total) for LSTs, apyBase or apy for lending
    val = df["apy"].astype(float)
    out = df.groupby("date")[["apy"]].mean().rename(columns={"apy": col_out})
    return out


def load_funding_daily(filename, col_out):
    df = pd.read_csv(os.path.join(RAW_DIR, filename))
    df["dt"] = pd.to_datetime(df["timestamp"], utc=True)
    df["date"] = df["dt"].dt.floor("D")
    # Sum of 3 8h settlements * 365 * 100, or mean_8h * 3 * 365 * 100 (identical when 3 settlements exist; mean*3*365*100 handles partial boundary days cleanly)
    daily = df.groupby("date")["fundingRate"].mean() * 3.0 * 365.0 * 100.0
    return daily.rename(col_out).to_frame()


# 1. Load DeFiLlama daily APYs (% p.a.)
jitosol = load_dl("jitosol", "jitosol_apy")
bnsol = load_dl("bnsol", "bnsol_apy")
msol = load_dl("msol", "msol_apy")
kamino_sol = load_dl("kamino_sol", "kamino_sol_apy")
save_usdc = load_dl("save_usdc", "save_usdc_apy")
jup_usdc = load_dl("jup_usdc", "jup_usdc_apy")

# 2. Load CEX daily annualised perp funding (% p.a.)
bn_usdt_f = load_funding_daily("binance_solusdt_funding.csv", "bn_usdt_fund_ann")
bn_coinm_f = load_funding_daily("binance_solusd_perp_funding.csv", "bn_coinm_fund_ann")
bb_usdt_f = load_funding_daily("bybit_solusdt_funding.csv", "bb_usdt_fund_ann")

# 3. Load Spot SOLUSDT, BNSOLSOL, and Dated Futures
spot = pd.read_csv(os.path.join(RAW_DIR, "binance_spot_solusdt_1d.csv"))
spot["date"] = pd.to_datetime(spot["timestamp"], utc=True).dt.floor("D")
spot = spot.set_index("date")[["close", "volume"]].rename(columns={"close": "sol_close", "volume": "sol_vol"})
spot["sol_ret_1d"] = np.log(spot["sol_close"] / spot["sol_close"].shift(1))
spot["sol_ret_30d"] = np.log(spot["sol_close"] / spot["sol_close"].shift(30)) * 100.0
spot["sol_rv_7d"] = spot["sol_ret_1d"].rolling(7).std() * np.sqrt(365.0) * 100.0
spot["sol_rv_30d"] = spot["sol_ret_1d"].rolling(30).std() * np.sqrt(365.0) * 100.0

bnsol_px = pd.read_csv(os.path.join(RAW_DIR, "binance_spot_bnsolsol_1d.csv"))
bnsol_px["date"] = pd.to_datetime(bnsol_px["timestamp"], utc=True).dt.floor("D")
bnsol_px = bnsol_px.set_index("date")[["close", "volume"]].rename(columns={"close": "bnsolsol_px", "volume": "bnsolsol_vol"})
bnsol_px["bnsolsol_ret_1d_pct"] = np.log(bnsol_px["bnsolsol_px"] / bnsol_px["bnsolsol_px"].shift(1)) * 100.0

def load_dated_basis(filename, expiry_str, prefix):
    df = pd.read_csv(os.path.join(RAW_DIR, filename))
    df["date"] = pd.to_datetime(df["timestamp"], utc=True).dt.floor("D")
    df = df.set_index("date")[["close", "volume"]].rename(columns={"close": f"{prefix}_close", "volume": f"{prefix}_vol"})
    df = df.join(spot[["sol_close"]], how="inner")
    exp_dt = pd.Timestamp(expiry_str, tz="UTC")
    dte = (exp_dt - df.index).total_seconds() / 86400.0
    df[f"{prefix}_dte"] = dte
    df[f"{prefix}_basis_ann"] = (df[f"{prefix}_close"] / df["sol_close"] - 1.0) * (365.0 / dte) * 100.0
    return df[[f"{prefix}_close", f"{prefix}_dte", f"{prefix}_basis_ann"]]

fut_dec26 = load_dated_basis("binance_coinm_solusd_261225_1d.csv", "2026-12-25 08:00:00", "dec26")
fut_mar27 = load_dated_basis("binance_coinm_solusd_270326_1d.csv", "2027-03-26 08:00:00", "mar27")

# 4. US 3-Month T-bill (^IRX) forward-filled over weekends
irx = pd.read_csv(os.path.join(RAW_DIR, "us_tbill_irx_1d.csv"))
irx["date"] = pd.to_datetime(irx["date"], utc=True)
irx = irx.set_index("date")[["irx_pct"]].resample("1D").ffill()

# 5. Merge unified daily panel on SOL spot calendar
panel = spot.join([
    jitosol, bnsol, msol, kamino_sol, save_usdc, jup_usdc,
    bn_usdt_f, bn_coinm_f, bb_usdt_f,
    bnsol_px, fut_dec26, fut_mar27, irx
], how="left")

# Derived CIP variables (% p.a.)
panel["irx_pct"] = panel["irx_pct"].ffill()
panel["stake_mean_apy"] = panel[["jitosol_apy", "bnsol_apy", "msol_apy"]].mean(axis=1)
# CIP theoretical unstaked perp/future carry = r_USDC; staked parity = r_USDC - r_stake
panel["cip_staked_jito_save"] = panel["save_usdc_apy"] - panel["jitosol_apy"]
panel["cip_staked_irx_jito"] = panel["irx_pct"] - panel["jitosol_apy"]
panel["perp_usdt_mean"] = panel[["bn_usdt_fund_ann", "bb_usdt_fund_ann"]].mean(axis=1)
panel["coinm_minus_usdt"] = panel["bn_coinm_fund_ann"] - panel["bn_usdt_fund_ann"]
panel["stake_minus_kamino_sol"] = panel["jitosol_apy"] - panel["kamino_sol_apy"]
panel["save_usdc_minus_irx"] = panel["save_usdc_apy"] - panel["irx_pct"]
panel["bnsol_excess_ret_bps"] = (panel["bnsolsol_ret_1d_pct"] - (panel["bnsol_apy"] / 365.0)) * 100.0

panel.to_csv(os.path.join(PROC_DIR, "solana_cip_daily_panel.csv"))
print(f"Saved solana_cip_daily_panel.csv: {len(panel)} days ({panel.index.min().strftime('%Y-%m-%d')} to {panel.index.max().strftime('%Y-%m-%d')})")
for col in ["jitosol_apy", "bnsol_apy", "msol_apy", "kamino_sol_apy", "save_usdc_apy", "jup_usdc_apy", "irx_pct", "bn_usdt_fund_ann", "bn_coinm_fund_ann", "bb_usdt_fund_ann", "dec26_basis_ann", "mar27_basis_ann"]:
    s = panel[col].dropna()
    print(f"  {col:18s}: n={len(s):4d}, mean={s.mean():6.2f}%, med={s.median():6.2f}%, std={s.std():6.2f}%, min={s.min():7.2f}%, max={s.max():6.2f}%")
