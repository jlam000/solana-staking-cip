"""Journal-grade deepening module for Paper #3 (Solana Staking CIP).

Produces offline-reproducible tables in data/processed/:
  1. solana_cip_extended_panel.csv & table_multiyear_cip.csv
     - Full 1,000-day (2024-03 to 2026-12) Binance funding & DeFi regime split
     - Expanded 635-day H1 staking-adjusted CIP panel (2025-03-26 to 2026-12-20)
  2. table_quarterly_panel.csv & table_dtv_band.csv
     - Stacked 4-cycle COIN-M quarterly futures (Jun26, Sep26, Dec26, Mar27)
     - Du-Tepper-Verdelhan (2018) asymmetric no-arbitrage band & LST TVL flow test
  3. table_1h_cascade.csv & table_jup_lending.csv
     - Full 15,913-hour BNSOL/SOL dislocation anatomy (incl. Oct 10, 2025 21:00 UTC)
     - Competitive DeFi lending convergence: Jupiter Lend USDC vs Save USDC vs ^IRX
  4. table_carry_backtest.csv & carry_equity_curves.csv
     - Unstaked vs. Staked (JitoSOL) Perp & Rolling Quarterly Cash-and-Carry
       across 0%, 25%, and 50% CEX margin haircuts with PSR/DSR metrics
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import norm
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def load_dl_with_tvl(name: str, apy_col: str, tvl_col: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / f"dl_{name}.csv")
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df["apy"] = df["apy"].astype(float)
    df["tvlUsd"] = df["tvlUsd"].astype(float)
    return df.groupby("date")[["apy", "tvlUsd"]].mean().rename(columns={"apy": apy_col, "tvlUsd": tvl_col})


def load_funding_daily(filename: str, col_out: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / filename)
    df["dt"] = pd.to_datetime(df["timestamp"], utc=True)
    df["date"] = df["dt"].dt.floor("D")
    daily = df.groupby("date")["fundingRate"].mean() * 3.0 * 365.0 * 100.0
    return daily.rename(col_out).to_frame()


def build_extended_panel() -> pd.DataFrame:
    print("=== [1] MULTI-YEAR (2024-2026) EXTENDED CIP PANEL & H1 (635 DAYS) ===")
    spot = pd.read_csv(RAW_DIR / "binance_spot_solusdt_1d.csv")
    spot["date"] = pd.to_datetime(spot["timestamp"], utc=True).dt.floor("D")
    spot = spot.set_index("date")[["close", "volume"]].rename(columns={"close": "sol_close", "volume": "sol_vol"})
    spot["sol_ret_1d"] = np.log(spot["sol_close"] / spot["sol_close"].shift(1))
    spot["sol_ret_30d"] = np.log(spot["sol_close"] / spot["sol_close"].shift(30)) * 100.0
    spot["sol_rv_7d"] = spot["sol_ret_1d"].rolling(7).std() * np.sqrt(365.0) * 100.0
    spot["sol_rv_30d"] = spot["sol_ret_1d"].rolling(30).std() * np.sqrt(365.0) * 100.0

    jito = load_dl_with_tvl("jitosol", "jitosol_apy", "jitosol_tvl")
    bnsol = load_dl_with_tvl("bnsol", "bnsol_apy", "bnsol_tvl")
    msol = load_dl_with_tvl("msol", "msol_apy", "msol_tvl")
    kam = load_dl_with_tvl("kamino_sol", "kamino_sol_apy", "kamino_sol_tvl")
    save = load_dl_with_tvl("save_usdc", "save_usdc_apy", "save_usdc_tvl")
    jup = load_dl_with_tvl("jup_usdc", "jup_usdc_apy", "jup_usdc_tvl")

    bn_usdt = load_funding_daily("binance_solusdt_funding_full.csv", "bn_usdt_fund_ann")
    bn_coinm = load_funding_daily("binance_solusd_perp_funding_full.csv", "bn_coinm_fund_ann")
    bb_usdt = load_funding_daily("bybit_solusdt_funding.csv", "bb_usdt_fund_ann")

    irx = pd.read_csv(RAW_DIR / "us_tbill_irx_full_1d.csv")
    irx["date"] = pd.to_datetime(irx["date"], utc=True)
    irx = irx.set_index("date")[["irx_pct"]].resample("1D").ffill()

    # Load all 4 quarterly contracts
    cycles = [
        ("binance_coinm_solusd_260626_1d.csv", "2026-06-26 08:00:00", "jun26"),
        ("binance_coinm_solusd_260925_1d.csv", "2026-09-25 08:00:00", "sep26"),
        ("binance_coinm_solusd_261225_1d.csv", "2026-12-25 08:00:00", "dec26"),
        ("binance_coinm_solusd_270326_1d.csv", "2027-03-26 08:00:00", "mar27"),
    ]
    fut_dfs = []
    for fn, exp_str, pfx in cycles:
        fdf = pd.read_csv(RAW_DIR / fn)
        fdf["date"] = pd.to_datetime(fdf["timestamp"], utc=True).dt.floor("D")
        fdf = fdf.set_index("date")[["close"]].rename(columns={"close": f"{pfx}_close"}).join(spot[["sol_close"]], how="inner")
        dte = (pd.Timestamp(exp_str, tz="UTC") - fdf.index).total_seconds() / 86400.0
        fdf[f"{pfx}_dte"] = dte
        fdf[f"{pfx}_basis_ann"] = (fdf[f"{pfx}_close"] / fdf["sol_close"] - 1.0) * (365.0 / np.maximum(dte, 0.5)) * 100.0
        fut_dfs.append(fdf[[f"{pfx}_close", f"{pfx}_dte", f"{pfx}_basis_ann"]])

    ext = spot.join([jito, bnsol, msol, kam, save, jup, bn_usdt, bn_coinm, bb_usdt, irx, *fut_dfs], how="left")
    ext["irx_pct"] = ext["irx_pct"].ffill()
    ext["cip_staked_jito_save"] = ext["save_usdc_apy"] - ext["jitosol_apy"]
    ext["cip_staked_irx_jito"] = ext["irx_pct"] - ext["jitosol_apy"]
    ext["lst_tvl_total_usd"] = ext[["jitosol_tvl", "bnsol_tvl", "msol_tvl"]].sum(axis=1, min_count=1)
    ext["lst_tvl_7d_pct"] = (ext["lst_tvl_total_usd"] / ext["lst_tvl_total_usd"].shift(7) - 1.0) * 100.0
    ext.to_csv(PROC_DIR / "solana_cip_extended_panel.csv")

    # Regime summary: 2024 Bull-Carry vs 2025-2026 Full Staking Window (N=635)
    reg_rows = []
    for label, sub in [
        ("2024 High-Carry (2024-03 to 2024-12, Unstaked)", ext.loc["2024-03-26":"2024-12-31"]),
        ("Full 1,000d Window (2024-03 to 2026-12)", ext.loc["2024-03-26":"2026-12-20"]),
        ("Expanded H1 Staking Sample (2025-03 to 2026-12, N=635)", ext.loc["2025-03-26":"2026-12-20"].dropna(subset=["bn_usdt_fund_ann", "jitosol_apy", "save_usdc_apy"])),
    ]:
        unstaked_gap = sub["bn_usdt_fund_ann"] - sub["save_usdc_apy"]
        t_u, p_u = stats.ttest_1samp(unstaked_gap.dropna(), 0.0)
        staked_gap = (sub["bn_usdt_fund_ann"] - sub["cip_staked_jito_save"]).dropna()
        t_s, p_s = stats.ttest_1samp(staked_gap, 0.0) if len(staked_gap) > 5 else (np.nan, np.nan)
        reg_rows.append({
            "regime": label,
            "n_days": len(sub),
            "bn_usdt_mean_pct": float(sub["bn_usdt_fund_ann"].mean()),
            "bn_coinm_mean_pct": float(sub["bn_coinm_fund_ann"].mean()),
            "save_usdc_mean_pct": float(sub["save_usdc_apy"].mean()),
            "irx_mean_pct": float(sub["irx_pct"].mean()),
            "jitosol_mean_pct": float(sub["jitosol_apy"].mean()) if sub["jitosol_apy"].notna().any() else np.nan,
            "unstaked_gap_pct": float(unstaked_gap.mean()),
            "unstaked_t": float(t_u),
            "unstaked_p": float(p_u),
            "staked_gap_pct": float(staked_gap.mean()) if len(staked_gap) > 5 else np.nan,
            "staked_t": float(t_s),
            "staked_p": float(p_s),
        })

    # HAC OLS on expanded 635-day H1 sample
    h1_635 = ext[["bn_usdt_fund_ann", "bn_coinm_fund_ann", "jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]].dropna()
    X_635 = sm.add_constant(h1_635[["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]])
    ols_usdt = sm.OLS(h1_635["bn_usdt_fund_ann"], X_635).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    ols_coinm = sm.OLS(h1_635["bn_coinm_fund_ann"], X_635).fit(cov_type="HAC", cov_kwds={"maxlags": 7})

    reg_df = pd.DataFrame(reg_rows)
    reg_df.to_csv(PROC_DIR / "table_multiyear_cip.csv", index=False)
    print(reg_df.to_string(index=False))
    print(f"\nExpanded 635d HAC OLS BN_USDT (R2={ols_usdt.rsquared:.4f}): save_beta={ols_usdt.params['save_usdc_apy']:+.4f} (p={ols_usdt.pvalues['save_usdc_apy']:.4f}), jito_beta={ols_usdt.params['jitosol_apy']:+.4f} (p={ols_usdt.pvalues['jitosol_apy']:.4f}), ret30_beta={ols_usdt.params['sol_ret_30d']:+.4f} (p={ols_usdt.pvalues['sol_ret_30d']:.4e})")
    print(f"Expanded 635d HAC OLS BN_COINM (R2={ols_coinm.rsquared:.4f}): save_beta={ols_coinm.params['save_usdc_apy']:+.4f} (p={ols_coinm.pvalues['save_usdc_apy']:.4f}), jito_beta={ols_coinm.params['jitosol_apy']:+.4f} (p={ols_coinm.pvalues['jitosol_apy']:.4f})")
    return ext


def build_quarterly_panel_and_dtv(ext: pd.DataFrame) -> None:
    print("\n=== [2] 4-CYCLE QUARTERLY FUTURES PANEL & DU-TEPPER-VERDELHAN BAND ===")
    cycles = [("jun26", "SOLUSD_260626"), ("sep26", "SOLUSD_260925"), ("dec26", "SOLUSD_261225"), ("mar27", "SOLUSD_270326")]
    stacked = []
    cyc_rows = []
    for pfx, sym in cycles:
        sub = ext[[f"{pfx}_basis_ann", f"{pfx}_dte", "bn_usdt_fund_ann", "bn_coinm_fund_ann", "jitosol_apy", "save_usdc_apy", "irx_pct", "cip_staked_jito_save", "sol_ret_30d", "sol_rv_7d", "lst_tvl_total_usd", "lst_tvl_7d_pct"]].dropna().copy()
        sub = sub[sub[f"{pfx}_dte"] >= 7.0].copy()
        sub["contract"] = sym
        sub["basis_ann"] = sub[f"{pfx}_basis_ann"]
        sub["dte"] = sub[f"{pfx}_dte"]
        stacked.append(sub)

        X = sm.add_constant(sub[["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]])
        res = sm.OLS(sub["basis_ann"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
        cyc_rows.append({
            "contract": sym,
            "n_days": len(sub),
            "mean_basis_pct": float(sub["basis_ann"].mean()),
            "mean_cip_staked_pct": float(sub["cip_staked_jito_save"].mean()),
            "jito_beta": float(res.params["jitosol_apy"]),
            "jito_p": float(res.pvalues["jitosol_apy"]),
            "save_beta": float(res.params["save_usdc_apy"]),
            "save_p": float(res.pvalues["save_usdc_apy"]),
            "ret30_beta": float(res.params["sol_ret_30d"]),
            "r2": float(res.rsquared),
        })

    q_panel = pd.concat(stacked)
    fe = pd.get_dummies(q_panel["contract"], drop_first=True, dtype=float)
    X_fe = sm.add_constant(pd.concat([q_panel[["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]], fe], axis=1))
    res_fe = sm.OLS(q_panel["basis_ann"], X_fe).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    cyc_rows.append({
        "contract": "Pooled 4-Cycle Panel (Contract FE)",
        "n_days": len(q_panel),
        "mean_basis_pct": float(q_panel["basis_ann"].mean()),
        "mean_cip_staked_pct": float(q_panel["cip_staked_jito_save"].mean()),
        "jito_beta": float(res_fe.params["jitosol_apy"]),
        "jito_p": float(res_fe.pvalues["jitosol_apy"]),
        "save_beta": float(res_fe.params["save_usdc_apy"]),
        "save_p": float(res_fe.pvalues["save_usdc_apy"]),
        "ret30_beta": float(res_fe.params["sol_ret_30d"]),
        "r2": float(res_fe.rsquared),
    })

    q_df = pd.DataFrame(cyc_rows)
    q_df.to_csv(PROC_DIR / "table_quarterly_panel.csv", index=False)
    print(q_df.to_string(index=False))

    # Du-Tepper-Verdelhan (2018) Asymmetric No-Arbitrage Band [r_USD - r_Jito - kappa, r_USD + kappa]
    dtv_rows = []
    h1_sub = ext[["bn_usdt_fund_ann", "save_usdc_apy", "jitosol_apy", "cip_staked_jito_save", "sol_rv_7d", "lst_tvl_total_usd", "lst_tvl_7d_pct"]].dropna()
    for instr, ser, base_df in [
        ("Quarterly Basis (4 Cycles Stacked, DTE>=7)", q_panel["basis_ann"], q_panel),
        ("Binance SOLUSDT Perp (635d Window)", h1_sub["bn_usdt_fund_ann"], h1_sub),
    ]:
        lo = base_df["cip_staked_jito_save"]
        hi = base_df["save_usdc_apy"]
        for kappa in [0.0, 1.0, 2.0, 3.0]:
            in_band = ((ser >= lo - kappa) & (ser <= hi + kappa)).mean() * 100.0
            below_lo = (ser < lo - kappa).mean() * 100.0
            above_hi = (ser > hi + kappa).mean() * 100.0
            dtv_rows.append({
                "instrument": instr,
                "n_obs": len(base_df),
                "friction_kappa_pct": kappa,
                "inside_band_pct": float(in_band),
                "below_staked_floor_pct": float(below_lo),
                "above_unstaked_ceil_pct": float(above_hi),
            })

    # Regress |basis - staked_CIP| on LST TVL log level, 7d TVL flow, RV_7d, and DTE
    q_panel["abs_cip_dev"] = (q_panel["basis_ann"] - q_panel["cip_staked_jito_save"]).abs()
    q_panel["ln_lst_tvl"] = np.log(q_panel["lst_tvl_total_usd"] / 1e9)
    X_dev = sm.add_constant(q_panel[["ln_lst_tvl", "lst_tvl_7d_pct", "sol_rv_7d", "dte"]])
    res_dev = sm.OLS(q_panel["abs_cip_dev"], X_dev).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    print(f"\nDu-Tepper-Verdelhan |Quarterly Basis - Staked CIP| ~ ln(LST_TVL_B) + TVL_7d_flow + RV_7d + DTE (n={len(q_panel)}, R2={res_dev.rsquared:.4f}):")
    for k in ["ln_lst_tvl", "lst_tvl_7d_pct", "sol_rv_7d", "dte"]:
        print(f"  {k:16s}: beta={res_dev.params[k]:+.4f} (t={res_dev.tvalues[k]:+.2f}, p={res_dev.pvalues[k]:.4f})")

    dtv_df = pd.DataFrame(dtv_rows)
    dtv_df.to_csv(PROC_DIR / "table_dtv_band.csv", index=False)
    print(dtv_df.to_string(index=False))


def build_1h_cascade_and_jup(ext: pd.DataFrame) -> None:
    print("\n=== [3] 1H INTRADAY BNSOL/SOL CASCADE ANATOMY & JUPITER LEND COMPARISON ===")
    bns = pd.read_csv(RAW_DIR / "binance_spot_bnsolsol_1h.csv")
    sol = pd.read_csv(RAW_DIR / "binance_spot_solusdt_1h.csv")
    bns["ts"] = pd.to_datetime(bns["timestamp"], utc=True)
    sol["ts"] = pd.to_datetime(sol["timestamp"], utc=True)
    h1 = pd.merge(
        bns[["ts", "open", "low", "close", "volume"]].rename(columns={"open": "bns_open", "low": "bns_low", "close": "bns_close", "volume": "bns_vol"}),
        sol[["ts", "close", "volume"]].rename(columns={"close": "sol_close", "volume": "sol_vol"}),
        on="ts",
        how="inner",
    ).sort_values("ts").set_index("ts")

    # Theoretical trailing fair peg = rolling 168h (7d) upper-half median or pre-event 24h median + drift;
    # simpler & causal: hourly excess return & deviation from causal 24h trailing max/median (trailing 72h 90th pct tracks accrued NAV cleanly!)
    # Even cleaner: deviation from causal 24h-shifted 24h rolling median adjusted by 5.4%/8760 per hour!
    h1["bns_ret_1h_bps"] = np.log(h1["bns_close"] / h1["bns_close"].shift(1)) * 10000.0
    h1["sol_ret_1h_pct"] = np.log(h1["sol_close"] / h1["sol_close"].shift(1)) * 100.0
    # Trailing pre-dislocation 24h reference peg (shifted by 1h to avoid lookahead, ignoring trivial 0.06 bps/h drift)
    h1["ref_peg"] = h1["bns_close"].shift(1).rolling(24).median()
    h1["peg_dev_bps"] = (h1["bns_close"] / h1["ref_peg"] - 1.0) * 10000.0
    h1["wick_dev_bps"] = (h1["bns_low"] / h1["ref_peg"] - 1.0) * 10000.0

    # AR(1) mean-reversion speed across stressed hours (|peg_dev_bps| > 15 bps or SOL 1h <= -2%)
    h1["d_dev"] = h1["peg_dev_bps"].diff()
    h1["lag_dev"] = h1["peg_dev_bps"].shift(1)
    h1["lag_sol_1h"] = h1["sol_ret_1h_pct"].shift(1)
    full_ar = sm.OLS(h1["d_dev"].dropna(), sm.add_constant(h1["lag_dev"].dropna())).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    phi_full = float(full_ar.params["lag_dev"])
    hl_full = -np.log(2) / np.log(1 + phi_full) if (-1 < phi_full < 0) else np.nan

    stress = h1[(h1["lag_dev"].abs() > 25.0)].dropna()
    stress_ar = sm.OLS(stress["d_dev"], sm.add_constant(stress["lag_dev"])).fit(cov_type="HC3")
    phi_stress = float(stress_ar.params["lag_dev"])
    hl_stress = -np.log(2) / np.log(1 + phi_stress) if (-1 < phi_stress < 0) else np.nan

    # Oct 10, 2025 cascade window extract
    oct_win = h1.loc["2025-10-10 20:00:00+00:00":"2025-10-11 04:00:00+00:00", ["bns_open", "bns_low", "bns_close", "bns_vol", "sol_ret_1h_pct", "peg_dev_bps", "wick_dev_bps"]].copy()
    print("Oct 10, 2025 Hourly Dislocation Trajectory:")
    print(oct_win.to_string())

    # All daily SOL <= -5% sell-off days mapped to 1h min close/low within that UTC day
    selloff_days = ext.index[ext["sol_ret_1d"] <= -0.05]
    daily_min_close = h1["peg_dev_bps"].resample("1D").min()
    daily_min_wick = h1["wick_dev_bps"].resample("1D").min()
    sel_close = daily_min_close.reindex(selloff_days).dropna()
    sel_wick = daily_min_wick.reindex(selloff_days).dropna()

    casc_rows = [
        {
            "metric": "Full 15,913h Sample Re-Peg AR(1)",
            "n_obs": len(h1.dropna(subset=["d_dev", "lag_dev"])),
            "mean_dev_bps": float(h1["peg_dev_bps"].mean()),
            "min_dev_bps": float(h1["peg_dev_bps"].min()),
            "min_wick_bps": float(h1["wick_dev_bps"].min()),
            "ar1_lambda": phi_full,
            "ar1_p": float(full_ar.pvalues["lag_dev"]),
            "half_life_hours": float(hl_full),
        },
        {
            "metric": "Dislocated Hours (|dev| > 25 bps)",
            "n_obs": len(stress),
            "mean_dev_bps": float(stress["lag_dev"].mean()),
            "min_dev_bps": float(stress["lag_dev"].min()),
            "min_wick_bps": float(stress["wick_dev_bps"].min()),
            "ar1_lambda": phi_stress,
            "ar1_p": float(stress_ar.pvalues["lag_dev"]),
            "half_life_hours": float(hl_stress),
        },
        {
            "metric": "SOL <= -5% Sell-Off Days (n=47, Intraday 1h Troughs)",
            "n_obs": len(sel_close),
            "mean_dev_bps": float(sel_close.mean()),
            "min_dev_bps": float(sel_close.min()),
            "min_wick_bps": float(sel_wick.min()),
            "ar1_lambda": np.nan,
            "ar1_p": np.nan,
            "half_life_hours": np.nan,
        },
    ]
    casc_df = pd.DataFrame(casc_rows)
    casc_df.to_csv(PROC_DIR / "table_1h_cascade.csv", index=False)
    print("\n1h BNSOL/SOL Cascade Summary:")
    print(casc_df.to_string(index=False))

    # Multi-protocol DeFi lending compression: Jupiter Lend USDC vs Save USDC vs ^IRX (280d window)
    jup = ext[["jup_usdc_apy", "save_usdc_apy", "irx_pct"]].dropna().copy()
    jup["jup_minus_irx"] = jup["jup_usdc_apy"] - jup["irx_pct"]
    jup["save_minus_irx"] = jup["save_usdc_apy"] - jup["irx_pct"]
    jup["jup_minus_save"] = jup["jup_usdc_apy"] - jup["save_usdc_apy"]
    jup_rows = []
    for col, lbl in [
        ("jup_minus_irx", "Jupiter Lend USDC minus US 3M T-Bill (^IRX)"),
        ("save_minus_irx", "Save USDC minus US 3M T-Bill (^IRX)"),
        ("jup_minus_save", "Jupiter Lend USDC minus Save USDC"),
    ]:
        t_v, p_v = stats.ttest_1samp(jup[col], 0.0)
        adf_s, adf_p = adfuller(jup[col])[:2]
        jup_rows.append({
            "spread": lbl,
            "n_days": len(jup),
            "mean_pct": float(jup[col].mean()),
            "median_pct": float(jup[col].median()),
            "std_pct": float(jup[col].std()),
            "t_stat": float(t_v),
            "p_val": float(p_v),
            "adf_stat": float(adf_s),
            "adf_p": float(adf_p),
        })
    jup_df = pd.DataFrame(jup_rows)
    jup_df.to_csv(PROC_DIR / "table_jup_lending.csv", index=False)
    print("\n2026 Multi-Issuer DeFi USD Lending vs T-Bill Convergence:")
    print(jup_df.to_string(index=False))


def psr_stat(r: pd.Series, sr_bench: float = 0.0) -> float:
    n = len(r)
    if n < 10 or r.std() == 0:
        return np.nan
    sr = r.mean() / r.std()
    sk = float(stats.skew(r))
    ku = float(stats.kurtosis(r, fisher=False))
    denom = np.sqrt(max(1.0 - sk * sr + ((ku - 1.0) / 4.0) * (sr ** 2), 1e-8))
    z = ((sr - sr_bench) * np.sqrt(n - 1)) / denom
    return float(norm.cdf(z))


def build_carry_backtest(ext: pd.DataFrame) -> None:
    print("\n=== [4] CAUSAL CASH-AND-CARRY STRATEGY BACKTEST (STAKED vs UNSTAKED) ===")
    # Evaluate over full 635-day staking window (2025-03-26..2026-12-20)
    w = ext.loc["2025-03-26":"2026-12-20", ["jitosol_apy", "save_usdc_apy", "irx_pct", "bn_usdt_fund_ann", "bn_coinm_fund_ann"]].dropna().copy()
    rf_d = w["irx_pct"] / 100.0 / 365.0
    jito_d = w["jitosol_apy"] / 100.0 / 365.0
    save_d = w["save_usdc_apy"] / 100.0 / 365.0
    perp_usdt_d = w["bn_usdt_fund_ann"] / 100.0 / 365.0
    perp_coinm_d = w["bn_coinm_fund_ann"] / 100.0 / 365.0

    # Strategy 1: Unstaked Cash-and-Carry (Long Spot SOL + Short 1x SOLUSDT Perp; 25% idle USDC earns 0, 75% earns funding carry - funding=0 spot)
    # To make collateral funding cleanly comparable on 100 USD equity:
    # Unstaked Perp: +100% notional short perp receiving/paying perp_d, 0 staking yield on spot SOL, 20% margin haircut optional
    # Staked Perp (haircut h in {0%, 25%, 50%}): (1-h)*JitoSOL staking yield + h*Save_USDC lending yield - short perp funding payment (= +perp_coinm_d when positive)
    # WAIT CAREFUL WITH SIGN! Short perp RECEIVES funding when fundingRate > 0!
    # Look at H1: CIP says short_future_carry = fundingRate (+ when contango/longs pay shorts) = r_USD - r_Jito => WAIT NO!
    # Wait: if Long JitoSOL (+r_Jito) + Short Perp (+fundingRate): total return = r_Jito + fundingRate!
    # That's why CIP forces fundingRate = r_USD - r_Jito, so r_Jito + fundingRate = r_USD!!
    # Check!! If fundingRate = -0.10% (unstaked perp funding < USD rates), then:
    #   Long Unstaked Spot SOL (0%) + Short Perp (-0.10% p.a.) = -0.10% p.a. (LOSES 3.9% vs T-Bill!)
    #   Long Staked JitoSOL (+6.07%) + Short Perp (-0.10% p.a.) = +5.97% p.a. (BEATS T-Bill by +2.1%!)
    #   Long Staked JitoSOL + Short COIN-M Perp (+1.98% p.a.) = +8.05% p.a.!
    # WITH realistic taker rebalancing + margin haircut h (fraction h held in Save USDC earning r_USDC rather than JitoSOL, shorting (1-h) SOL notional to remain delta-neutral!)
    strat_returns = {}
    strat_returns["Unstaked Spot + Short USDT Perp (0% Haircut)"] = 0.0 + perp_usdt_d
    strat_returns["Unstaked Spot + Short COIN-M Perp (0% Haircut)"] = 0.0 + perp_coinm_d
    for h in [0.0, 0.25, 0.50]:
        lbl_u = f"JitoSOL + Short USDT Perp ({int(h*100)}% Margin Haircut)"
        lbl_c = f"JitoSOL + Short COIN-M Perp ({int(h*100)}% Margin Haircut)"
        # Delta neutral with haircut h: put (1-h) in JitoSOL + short (1-h) Perp, put h in Save USDC! Minus 10 bps p.a. annualized rebalancing drag (~0.27 bps/day? 10 bps/yr = 0.0010/365)
        rebal_drag = 0.0010 / 365.0
        strat_returns[lbl_u] = (1.0 - h) * (jito_d + perp_usdt_d) + h * save_d - rebal_drag
        strat_returns[lbl_c] = (1.0 - h) * (jito_d + perp_coinm_d) + h * save_d - rebal_drag

    # Also build 2026 Rolling Dated Quarterly Carry (Dec 26, 2025 -> Dec 20, 2026) using active front COIN-M future (DTE >= 7)!
    q_sub = ext.loc["2025-12-26":"2026-12-20"].copy()
    # Select front-active contract per day with DTE >= 7: jun26 -> sep26 -> dec26 -> mar27
    front_basis = pd.Series(np.nan, index=q_sub.index)
    for d in q_sub.index:
        for pfx in ["jun26", "sep26", "dec26", "mar27"]:
            dte_val = q_sub.loc[d, f"{pfx}_dte"]
            bas_val = q_sub.loc[d, f"{pfx}_basis_ann"]
            if pd.notna(dte_val) and dte_val >= 7.0 and pd.notna(bas_val):
                front_basis.loc[d] = bas_val
                break
    q_valid = pd.DataFrame({
        "front_basis_d": front_basis / 100.0 / 365.0,
        "jito_d": q_sub["jitosol_apy"] / 100.0 / 365.0,
        "save_d": q_sub["save_usdc_apy"] / 100.0 / 365.0,
        "irx_d": q_sub["irx_pct"] / 100.0 / 365.0,
        "usdt_d": q_sub["bn_usdt_fund_ann"] / 100.0 / 365.0,
    }).dropna()

    bt_rows = []
    curves = pd.DataFrame(index=w.index)
    for name, r in strat_returns.items():
        ex = r - rf_d
        eq = (1.0 + r).cumprod()
        curves[name] = eq
        cagr = (float(eq.iloc[-1]) ** (365.0 / len(r)) - 1.0) * 100.0
        vol = float(r.std() * np.sqrt(365.0) * 100.0)
        es = float((ex.mean() * 365.0) / (ex.std() * np.sqrt(365.0))) if ex.std() > 0 else np.nan
        dd = float((eq / eq.cummax() - 1.0).min() * 100.0)
        bt_rows.append({
            "window": "Full 635d (2025-03 to 2026-12)",
            "strategy": name,
            "n_days": len(r),
            "cagr_pct": cagr,
            "vol_pct": vol,
            "excess_sharpe": es,
            "max_dd_pct": dd,
            "psr_zero": psr_stat(ex, 0.0),
            "win_days_pct": float((r > 0).mean() * 100.0),
        })

    # 2026 Rolling Dated Quarterly Carry (exact realized daily basis convergence + staking yield - 4 rolls/yr * 10 bps fee = 40 bps/yr)
    roll_drag = 0.0040 / 365.0
    q_strats = {
        "2026 Unstaked Rolling Quarterly Carry (0% Haircut)": q_valid["front_basis_d"] - roll_drag,
        "2026 JitoSOL Rolling Quarterly Carry (25% Haircut)": 0.75 * (q_valid["jito_d"] + q_valid["front_basis_d"]) + 0.25 * q_valid["save_d"] - roll_drag,
        "2026 JitoSOL + USDT Perp (25% Haircut, Same 2026 Window)": 0.75 * (q_valid["jito_d"] + q_valid["usdt_d"]) + 0.25 * q_valid["save_d"] - (0.0010 / 365.0),
    }
    for name, r in q_strats.items():
        ex = r - q_valid["irx_d"]
        eq = (1.0 + r).cumprod()
        cagr = (float(eq.iloc[-1]) ** (365.0 / len(r)) - 1.0) * 100.0
        vol = float(r.std() * np.sqrt(365.0) * 100.0)
        es = float((ex.mean() * 365.0) / (ex.std() * np.sqrt(365.0))) if ex.std() > 0 else np.nan
        dd = float((eq / eq.cummax() - 1.0).min() * 100.0)
        bt_rows.append({
            "window": "2026 Full Year (Dec 2025 to Dec 2026)",
            "strategy": name,
            "n_days": len(r),
            "cagr_pct": cagr,
            "vol_pct": vol,
            "excess_sharpe": es,
            "max_dd_pct": dd,
            "psr_zero": psr_stat(ex, 0.0),
            "win_days_pct": float((r > 0).mean() * 100.0),
        })

    bt_df = pd.DataFrame(bt_rows)
    bt_df.to_csv(PROC_DIR / "table_carry_backtest.csv", index=False)
    curves.to_csv(PROC_DIR / "carry_equity_curves.csv")
    print(bt_df.to_string(index=False))


def main() -> None:
    ext = build_extended_panel()
    build_quarterly_panel_and_dtv(ext)
    build_1h_cascade_and_jup(ext)
    build_carry_backtest(ext)
    print("\n[OK] All 4 Paper #3 deepened tables saved to data/processed/.")


if __name__ == "__main__":
    main()
