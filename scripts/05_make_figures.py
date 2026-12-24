import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(ROOT, "data", "processed")
FIG_DIR = os.path.join(ROOT, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "legend.fontsize": 8.2,
    "figure.dpi": 200,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

df = pd.read_csv(os.path.join(PROC_DIR, "solana_cip_daily_panel.csv"), index_col=0, parse_dates=True)

# Print Oct 9-13 2025 cascade window for BNSOL/SOL
oct_win = df.loc["2025-10-09":"2025-10-13", ["sol_close", "sol_ret_1d", "bnsolsol_px", "bnsol_excess_ret_bps"]]
print("Oct 9-13 2025 BNSOL/SOL cascade window:")
print(oct_win.to_string())

# ==============================================================================
# Figure 1: H1 CIP Wedge & Yield Term Structure (501-Day Window)
# ==============================================================================
h1 = df.loc["2025-08-07":].copy()
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.4))

ax1.plot(h1.index, h1["bn_usdt_fund_ann"].rolling(14).mean(), label="Binance SOLUSDT Perp (14d MA)", lw=1.2, color="#1f77b4")
ax1.plot(h1.index, h1["save_usdc_apy"].rolling(14).mean(), label="Unstaked CIP: Save USDC (14d MA)", lw=1.1, ls="--", color="#ff7f0e")
ax1.plot(h1.index, h1["cip_staked_jito_save"].rolling(14).mean(), label="Staked CIP: Save USDC - JitoSOL (14d MA)", lw=1.3, color="#2ca02c")
ax1.axhline(0, color="black", lw=0.6, ls=":")
ax1.set_title("Panel A: Perpetual Carry vs. Unstaked & Staking-Adjusted CIP Benchmarks (Aug 2025 – Dec 2026)")
ax1.set_ylabel("Annualised Rate (% p.a.)")
ax1.legend(frameon=False, loc="lower left", ncol=2)
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

y_sub = df.loc["2025-03-26":].copy()
ax2.plot(y_sub.index, y_sub["jitosol_apy"], label="JitoSOL (Stake + MEV)", lw=1.1, color="#d62728")
ax2.plot(y_sub.index, y_sub["bnsol_apy"], label="BNSOL", lw=1.0, color="#9467bd", alpha=0.85)
ax2.plot(y_sub.index, y_sub["kamino_sol_apy"], label="Kamino SOL Lend", lw=0.9, color="#1f77b4", alpha=0.75)
ax2.plot(y_sub.index, y_sub["irx_pct"], label="US 3M T-Bill (^IRX)", lw=1.2, ls="--", color="black")
ax2.set_title("Panel B: Solana Staking, Lending, and US Treasury Benchmarks (Mar 2025 – Dec 2026)")
ax2.set_ylabel("Annualised Yield (% p.a.)")
ax2.legend(frameon=False, loc="upper right", ncol=2)
ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig1_h1_cip_wedge.png"), bbox_inches="tight")
plt.close()

# ==============================================================================
# Figure 2: H2 Dated Quarterly Futures Basis vs. Staked CIP
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [1.35, 1]})
d26 = df[df["dec26_dte"] >= 7].dropna(subset=["dec26_basis_ann", "cip_staked_jito_save"])
m27 = df[df["mar27_dte"] >= 7].dropna(subset=["mar27_basis_ann", "cip_staked_jito_save"])

ax1.plot(d26.index, d26["dec26_basis_ann"], label="SOLUSD_261225 Basis", lw=1.2, color="#1f77b4")
ax1.plot(m27.index, m27["mar27_basis_ann"], label="SOLUSD_270326 Basis", lw=1.2, color="#d62728")
ax1.plot(d26.index, d26["cip_staked_jito_save"], label="Staked CIP (Save USDC - Jito)", lw=1.1, ls="--", color="#2ca02c")
ax1.axhline(0, color="black", lw=0.6, ls=":")
ax1.set_title("Panel A: Dated Quarterly Futures Basis vs. Staked CIP")
ax1.set_ylabel("Annualised Basis / Carry (% p.a.)")
ax1.legend(frameon=False, loc="lower left")
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

# Scatter Save USDC vs SOLUSD_261225 basis
ax2.scatter(d26["save_usdc_apy"], d26["dec26_basis_ann"], s=20, alpha=0.65, color="#1f77b4", label="SOLUSD_261225")
ax2.scatter(m27["save_usdc_apy"], m27["mar27_basis_ann"], s=22, alpha=0.75, marker="^", color="#d62728", label="SOLUSD_270326")
m, b = np.polyfit(m27["save_usdc_apy"], m27["mar27_basis_ann"], 1)
xs = np.linspace(m27["save_usdc_apy"].min(), m27["save_usdc_apy"].max(), 50)
ax2.plot(xs, m * xs + b, color="#d62728", lw=1.3, label=f"Mar27 OLS slope={m:.2f} (R²=0.41)")
ax2.set_title("Panel B: Dated Basis vs. On-Chain USDC Lending Yield")
ax2.set_xlabel("Save USDC Lending APY (% p.a.)")
ax2.set_ylabel("Annualised Quarterly Basis (% p.a.)")
ax2.legend(frameon=False, loc="upper left")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig2_h2_dated_basis.png"), bbox_inches="tight")
plt.close()

# ==============================================================================
# Figure 3: H3 On-Chain Lending Equilibrium (635 Days)
# ==============================================================================
h3 = df[["jitosol_apy", "kamino_sol_apy", "stake_minus_kamino_sol", "save_usdc_apy", "irx_pct"]].dropna()
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))

ax1.plot(h3.index, h3["stake_minus_kamino_sol"], lw=0.9, color="#2ca02c")
ax1.axhline(h3["stake_minus_kamino_sol"].mean(), color="black", ls="--", lw=1.0, label=f"Mean = +{h3['stake_minus_kamino_sol'].mean():.2f}% p.a.")
ax1.axhline(0, color="gray", ls=":", lw=0.7)
ax1.set_title("Panel A: JitoSOL Staking minus Kamino SOL Lend Spread")
ax1.set_ylabel("Yield Spread (% p.a.)")
ax1.legend(frameon=False, loc="lower left")
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

ax2.plot(h3.index, h3["save_usdc_apy"], lw=0.9, color="#1f77b4", label="Save USDC Lend APY")
ax2.plot(h3.index, h3["irx_pct"], lw=1.2, ls="--", color="#d62728", label="US 3M T-Bill (^IRX)")
ax2.set_title("Panel B: Solana USDC Lending vs. US 3M T-Bill")
ax2.set_ylabel("Annualised Yield (% p.a.)")
ax2.legend(frameon=False, loc="upper right")
ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig3_h3_lending_equilibrium.png"), bbox_inches="tight")
plt.close()

# ==============================================================================
# Figure 4: H4 BNSOL/SOL Secondary-Market Peg & Oct 10 Cascade
# ==============================================================================
h4 = df[["bnsolsol_px", "bnsol_excess_ret_bps", "sol_ret_1d"]].dropna().copy()
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [1.35, 1]})

ax1.plot(h4.index, h4["bnsol_excess_ret_bps"], lw=0.8, color="#9467bd")
ax1.axhline(0, color="black", lw=0.6, ls="--")
ax1.annotate("Oct 10, 2025\n(-228.5 bps)", xy=(pd.Timestamp("2025-10-10", tz="UTC"), -228.5),
             xytext=(pd.Timestamp("2025-11-15", tz="UTC"), -200),
             arrowprops=dict(arrowstyle="->", color="#d62728", lw=0.9), fontsize=8, color="#d62728")
ax1.set_title("Panel A: Daily BNSOL/SOL Excess Return Over Accrued Yield")
ax1.set_ylabel("Daily Excess Return (bps)")
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

ax2.scatter(h4["sol_ret_1d"] * 100, h4["bnsol_excess_ret_bps"], s=14, alpha=0.55, color="#1f77b4")
ax2.axhline(0, color="black", lw=0.6, ls="--")
ax2.axvline(0, color="black", lw=0.6, ls="--")
ax2.set_title("Panel B: BNSOL/SOL Peg Dislocation vs. SOL Daily Return")
ax2.set_xlabel("SOL Daily Log Return (%)")
ax2.set_ylabel("BNSOL/SOL Excess Return (bps)")

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "fig4_h4_bnsol_peg.png"), bbox_inches="tight")
plt.close()

# ==============================================================================
# Figure 5: 1h Oct 10 Cascade Anatomy & Cumulative Cash-and-Carry Backtest
# ==============================================================================
eq_path = os.path.join(PROC_DIR, "carry_equity_curves.csv")
bns_1h_path = os.path.join(ROOT, "data", "raw", "binance_spot_bnsolsol_1h.csv")
if os.path.exists(eq_path) and os.path.exists(bns_1h_path):
    eq = pd.read_csv(eq_path, index_col=0, parse_dates=True)
    b1h = pd.read_csv(bns_1h_path)
    b1h["ts"] = pd.to_datetime(b1h["timestamp"], utc=True)
    b1h = b1h.set_index("ts").loc["2025-10-10 18:00:00+00:00":"2025-10-11 08:00:00+00:00"].copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    # Panel A: Oct 10-11 1h BNSOL/SOL close & intraday low vs pre-crash peg
    ax1.plot(b1h.index, b1h["close"], marker="o", ms=3.5, lw=1.5, color="#1f77b4", label="1h Close (BNSOL/SOL)")
    ax1.plot(b1h.index, b1h["low"], marker="v", ms=3.5, lw=1.0, ls="--", color="#d62728", alpha=0.8, label="1h Intraday Low Wick")
    ax1.axhline(1.0746, color="#2ca02c", lw=1.0, ls=":", label="Pre-Crash 24h Peg (1.0746)")
    ax1.annotate("21:00 UTC Close: 0.820\n(Wick Low: 0.129)",
                 xy=(pd.Timestamp("2025-10-10 21:00:00+00:00"), 0.820),
                 xytext=(pd.Timestamp("2025-10-10 22:30:00+00:00"), 0.56),
                 arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=0.9), fontsize=8, color="#1f77b4")
    ax1.text(0.45, 0.22, "AR(1) Re-Peg Half-Life:\n0.85h full | 0.82h stress",
             transform=ax1.transAxes, fontsize=7.8,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#f8f9fa", edgecolor="#cccccc"))
    ax1.set_ylim(0.05, 1.15)
    ax1.set_title("Panel A: Oct 10, 2025 BNSOL/SOL 1h Flash Dislocation")
    ax1.set_ylabel("BNSOL / SOL Exchange Rate")
    ax1.xaxis.set_major_locator(mdates.HourLocator(interval=3))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%d %H:%M"))
    ax1.legend(frameon=False, loc="lower right", fontsize=7.8)

    # Panel B: Cumulative Staked vs Unstaked Cash-and-Carry Equity (635d)
    cols_plot = [
        ("JitoSOL + Short COIN-M Perp (25% Margin Haircut)", "JitoSOL + COIN-M (25% Haircut, 7.15% CAGR)", "#2ca02c", "-"),
        ("JitoSOL + Short USDT Perp (25% Margin Haircut)", "JitoSOL + USDT (25% Haircut, 5.73% CAGR)", "#1f77b4", "-"),
        ("Unstaked Spot + Short COIN-M Perp (0% Haircut)", "Unstaked + COIN-M (0% Haircut, 2.01% CAGR)", "#ff7f0e", "--"),
        ("Unstaked Spot + Short USDT Perp (0% Haircut)", "Unstaked + USDT (0% Haircut, 0.22% CAGR)", "#d62728", ":"),
    ]
    for col, lbl, clr, ls in cols_plot:
        if col in eq.columns:
            ax2.plot(eq.index, (eq[col] - 1.0) * 100.0, lw=1.4, ls=ls, color=clr, label=lbl)
    ax2.axhline(0, color="black", lw=0.6, ls=":")
    ax2.set_title("Panel B: Cumulative Cash-and-Carry Return (635d, Net)")
    ax2.set_ylabel("Cumulative Net Return (%)")
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax2.legend(frameon=False, loc="upper left", fontsize=7.3)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_deepened_dtv_cascade_carry.png"), bbox_inches="tight")
    plt.close()
    print("Saved 5 figures to", FIG_DIR)
else:
    print("Saved 4 figures to", FIG_DIR)
