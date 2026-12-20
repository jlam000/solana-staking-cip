import os
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.stattools import adfuller, coint

warnings.filterwarnings("ignore")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(ROOT, "data", "processed")

df = pd.read_csv(os.path.join(PROC_DIR, "solana_cip_daily_panel.csv"), index_col=0, parse_dates=True)

# ==============================================================================
# H1: COVERED INTEREST PARITY & STAKING WEDGE (500-DAY PERP & 635-DAY YIELD PANEL)
# ==============================================================================
print("=== H1: COVERED INTEREST PARITY & THE STAKING YIELD WEDGE ===")
h1 = df[["bn_usdt_fund_ann", "bn_coinm_fund_ann", "bb_usdt_fund_ann", "jitosol_apy", "save_usdc_apy", "irx_pct", "cip_staked_jito_save", "cip_staked_irx_jito", "coinm_minus_usdt", "sol_ret_30d", "sol_rv_7d"]].dropna().copy()
print(f"H1 overlapping daily sample: n={len(h1)} days ({h1.index.min().strftime('%Y-%m-%d')} to {h1.index.max().strftime('%Y-%m-%d')})")

for label, col in [
    ("Binance SOLUSDT perp", "bn_usdt_fund_ann"),
    ("Binance SOLUSD_PERP", "bn_coinm_fund_ann"),
    ("Bybit SOLUSDT perp", "bb_usdt_fund_ann"),
    ("JitoSOL APY (stake+MEV)", "jitosol_apy"),
    ("Save USDC Lend APY", "save_usdc_apy"),
    ("US 3M T-Bill (IRX)", "irx_pct"),
    ("CIP Staked (Save - Jito)", "cip_staked_jito_save"),
    ("CIP Staked (IRX - Jito)", "cip_staked_irx_jito"),
]:
    print(f"  {label:26s}: mean={h1[col].mean():+6.2f}%, med={h1[col].median():+6.2f}%, std={h1[col].std():5.2f}%")

# Test 1: Does perp funding sit significantly below unstaked USD rate (Save USDC & IRX)?
for usd_col, usd_lbl in [("save_usdc_apy", "Save USDC"), ("irx_pct", "US T-Bill IRX")]:
    gap_unstaked = h1["bn_usdt_fund_ann"] - h1[usd_col]
    t_u, p_u = stats.ttest_1samp(gap_unstaked, 0.0)
    print(f"  Unstaked CIP gap (BN_USDT - {usd_lbl}): mean={gap_unstaked.mean():+.2f}% p.a. (t={t_u:.2f}, p={p_u:.4e})")

# Compare against staking-adjusted CIP benchmark (r_USD - r_Jito)
for usd_col, cip_col, lbl in [("save_usdc_apy", "cip_staked_jito_save", "Save_USDC - Jito"), ("irx_pct", "cip_staked_irx_jito", "IRX - Jito")]:
    gap_staked = h1["bn_usdt_fund_ann"] - h1[cip_col]
    t_s, p_s = stats.ttest_1samp(gap_staked, 0.0)
    print(f"  Staked CIP gap   (BN_USDT - [{lbl}]): mean={gap_staked.mean():+.2f}% p.a. (t={t_s:.2f}, p={p_s:.4e})")

# Regression of Binance USDT perp funding & COIN-M - USDT spread on Jito APY, Save USDC APY, SOL 30d return, RV_7d
X_h1 = sm.add_constant(h1[["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]])
for y_col, y_lbl in [("bn_usdt_fund_ann", "Binance SOLUSDT Funding"), ("bn_coinm_fund_ann", "Binance SOLUSD_PERP Funding"), ("coinm_minus_usdt", "COIN-M minus USDT Spread")]:
    res = sm.OLS(h1[y_col], X_h1).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    print(f"\nHAC OLS: {y_lbl} (n={len(h1)}, R2={res.rsquared:.4f}):")
    for k in ["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]:
        print(f"  {k:15s}: beta={res.params[k]:+.4f} (HAC SE={res.bse[k]:.4f}, t={res.tvalues[k]:+.2f}, p={res.pvalues[k]:.4f})")

# ==============================================================================
# H2: DATED QUARTERLY FUTURES BASIS vs STAKING-ADJUSTED CARRY
# ==============================================================================
print("\n=== H2: DATED QUARTERLY FUTURES BASIS vs STAKING-ADJUSTED CARRY ===")
for prefix, label in [("dec26", "SOLUSD_261225"), ("mar27", "SOLUSD_270326")]:
    sub = df[[f"{prefix}_basis_ann", f"{prefix}_dte", "bn_usdt_fund_ann", "bn_coinm_fund_ann", "jitosol_apy", "save_usdc_apy", "cip_staked_jito_save", "sol_ret_30d", "sol_rv_7d"]].dropna().copy()
    # Filter DTE >= 7 to avoid expiry-week noise
    sub_clean = sub[sub[f"{prefix}_dte"] >= 7.0].copy()
    print(f"{label} (DTE >= 7, n={len(sub_clean)} days, DTE range={sub_clean[f'{prefix}_dte'].min():.0f}–{sub_clean[f'{prefix}_dte'].max():.0f}d):")
    print(f"  Mean basis = {sub_clean[f'{prefix}_basis_ann'].mean():+.2f}% p.a. (med={sub_clean[f'{prefix}_basis_ann'].median():+.2f}%, std={sub_clean[f'{prefix}_basis_ann'].std():.2f}%)")
    print(f"  Mean BN_USDT funding same window = {sub_clean['bn_usdt_fund_ann'].mean():+.2f}% p.a., BN_COINM = {sub_clean['bn_coinm_fund_ann'].mean():+.2f}% p.a.")
    print(f"  Mean Staked CIP (Save - Jito) same window = {sub_clean['cip_staked_jito_save'].mean():+.2f}% p.a.")

    # Cointegration between dated basis and 7d rolling perp funding (or spot-level)
    c_stat, c_p, _ = coint(sub_clean[f"{prefix}_basis_ann"], sub_clean["bn_coinm_fund_ann"])
    r_bp, p_bp = stats.pearsonr(sub_clean[f"{prefix}_basis_ann"], sub_clean["bn_coinm_fund_ann"])
    print(f"  Corr(basis, BN_COINM_fund) = {r_bp:.4f} (p={p_bp:.4e}); Engle-Granger coint t={c_stat:.3f} (p={c_p:.4f})")

    # Regression of dated basis on Jito APY, Save USDC APY, RV_7d, SOL_ret_30d
    X_b = sm.add_constant(sub_clean[["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]])
    res_b = sm.OLS(sub_clean[f"{prefix}_basis_ann"], X_b).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    print(f"  HAC OLS {label} basis (R2={res_b.rsquared:.4f}):")
    for k in ["jitosol_apy", "save_usdc_apy", "sol_ret_30d", "sol_rv_7d"]:
        print(f"    {k:15s}: beta={res_b.params[k]:+.4f} (HAC SE={res_b.bse[k]:.4f}, t={res_b.tvalues[k]:+.2f}, p={res_b.pvalues[k]:.4f})")

# ==============================================================================
# H3: ON-CHAIN LENDING RATES & VALIDATOR YIELD EQUILIBRIUM (635 DAYS)
# ==============================================================================
print("\n=== H3: ON-CHAIN LENDING RATES vs STAKING YIELD & US T-BILL ===")
h3 = df[["jitosol_apy", "kamino_sol_apy", "stake_minus_kamino_sol", "save_usdc_apy", "irx_pct", "save_usdc_minus_irx", "sol_rv_30d", "sol_ret_30d"]].dropna().copy()
print(f"H3 sample: n={len(h3)} days ({h3.index.min().strftime('%Y-%m-%d')} to {h3.index.max().strftime('%Y-%m-%d')})")

t_sk, p_sk = stats.ttest_1samp(h3["stake_minus_kamino_sol"], 0.0)
adf_sk = adfuller(h3["stake_minus_kamino_sol"])
print(f"  Staking - Kamino SOL Lend: mean={h3['stake_minus_kamino_sol'].mean():+.2f}% p.a. (std={h3['stake_minus_kamino_sol'].std():.2f}%, t={t_sk:.2f}, p={p_sk:.4e}), ADF={adf_sk[0]:.3f} (p={adf_sk[1]:.4e})")
print(f"  % days JitoSOL > Kamino SOL: {(h3['stake_minus_kamino_sol'] > 0).mean()*100:.1f}%")

t_ui, p_ui = stats.ttest_1samp(h3["save_usdc_minus_irx"], 0.0)
adf_ui = adfuller(h3["save_usdc_minus_irx"])
print(f"  Save USDC - US T-Bill IRX: mean={h3['save_usdc_minus_irx'].mean():+.2f}% p.a. (std={h3['save_usdc_minus_irx'].std():.2f}%, t={t_ui:.2f}, p={p_ui:.4e}), ADF={adf_ui[0]:.3f} (p={adf_ui[1]:.4e})")

# Regress Save USDC - IRX spread on SOL_RV_30d & SOL_ret_30d
X_u = sm.add_constant(h3[["sol_rv_30d", "sol_ret_30d"]])
res_u = sm.OLS(h3["save_usdc_minus_irx"], X_u).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
print(f"  HAC OLS (Save_USDC - IRX) ~ RV_30d + Ret_30d (R2={res_u.rsquared:.4f}):")
for k in ["sol_rv_30d", "sol_ret_30d"]:
    print(f"    {k:12s}: beta={res_u.params[k]:+.4f} (HAC SE={res_u.bse[k]:.4f}, t={res_u.tvalues[k]:+.2f}, p={res_u.pvalues[k]:.4f})")

# ==============================================================================
# H4: LST SECONDARY-MARKET PEG & STRESS DISLOCATIONS (BNSOL/SOL, 662 DAYS)
# ==============================================================================
print("\n=== H4: BNSOL/SOL SECONDARY-MARKET EXCESS RETURN & STRESS DISLOCATIONS ===")
h4 = df[["bnsolsol_px", "bnsolsol_ret_1d_pct", "bnsol_apy", "bnsol_excess_ret_bps", "sol_ret_1d", "sol_rv_7d"]].dropna().copy()
h4["sol_ret_1d_pct"] = h4["sol_ret_1d"] * 100.0
h4["neg_ret_pct"] = np.minimum(h4["sol_ret_1d_pct"], 0.0)
h4["crash_day"] = (h4["sol_ret_1d_pct"] <= -5.0).astype(int)
print(f"H4 sample: n={len(h4)} days ({h4.index.min().strftime('%Y-%m-%d')} to {h4.index.max().strftime('%Y-%m-%d')})")
t_ex, p_ex = stats.ttest_1samp(h4["bnsol_excess_ret_bps"], 0.0)
print(f"  Daily excess BNSOL/SOL return: mean={h4['bnsol_excess_ret_bps'].mean():+.2f} bps/day (std={h4['bnsol_excess_ret_bps'].std():.2f} bps, t={t_ex:.2f}, p={p_ex:.4f})")
print(f"  Worst single-day excess de-peg: {h4['bnsol_excess_ret_bps'].min():+.1f} bps on {h4['bnsol_excess_ret_bps'].idxmin().strftime('%Y-%m-%d')} (SOL ret={h4.loc[h4['bnsol_excess_ret_bps'].idxmin(), 'sol_ret_1d_pct']:+.2f}%)")
print(f"  Crash days (SOL <= -5%, n={h4['crash_day'].sum()}): mean excess={h4.loc[h4['crash_day']==1, 'bnsol_excess_ret_bps'].mean():+.2f} bps vs calm={h4.loc[h4['crash_day']==0, 'bnsol_excess_ret_bps'].mean():+.2f} bps")

# Regression of daily excess return on SOL downside return, SOL positive return, and RV_7d
h4["pos_ret_pct"] = np.maximum(h4["sol_ret_1d_pct"], 0.0)
X_4 = sm.add_constant(h4[["neg_ret_pct", "pos_ret_pct", "sol_rv_7d"]])
res_4 = sm.OLS(h4["bnsol_excess_ret_bps"], X_4).fit(cov_type="HC3")
print(f"  HC3 OLS excess_ret_bps ~ neg_ret + pos_ret + RV_7d (R2={res_4.rsquared:.4f}):")
for k in ["neg_ret_pct", "pos_ret_pct", "sol_rv_7d"]:
    print(f"    {k:12s}: beta={res_4.params[k]:+.4f} (HC3 SE={res_4.bse[k]:.4f}, t={res_4.tvalues[k]:+.2f}, p={res_4.pvalues[k]:.4f})")

# Check next-day mean reversion (AR(1) on excess return)
h4["lag_excess"] = h4["bnsol_excess_ret_bps"].shift(1)
ar4 = h4[["bnsol_excess_ret_bps", "lag_excess"]].dropna()
res_ar4 = sm.OLS(ar4["bnsol_excess_ret_bps"], sm.add_constant(ar4["lag_excess"])).fit(cov_type="HC3")
print(f"  Next-day mean reversion (AR(1) on excess_ret_bps): phi={res_ar4.params['lag_excess']:+.4f} (HC3 SE={res_ar4.bse['lag_excess']:.4f}, t={res_ar4.tvalues['lag_excess']:+.2f}, p={res_ar4.pvalues['lag_excess']:.4e})")
