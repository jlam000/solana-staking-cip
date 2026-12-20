# Staking-Adjusted Covered Interest Parity on Solana: Validator Yields, Perpetual Carry, and Dated Futures Basis

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**Working Paper:** [paper/PAPER.pdf](paper/PAPER.pdf) · [paper/PAPER.md](paper/PAPER.md)  
**JEL Classification:** G12, G13, G15

---

## Overview

This repository tests **Staking-Adjusted Covered Interest Rate Parity (CIP)** on Solana across a multi-year daily panel (`2024`–`2026`), linking native Proof-of-Stake + Jito MEV yields (`JitoSOL`, `BNSOL`, `mSOL`), on-chain lending (`Kamino SOL`, `Save USDC`, `Jupiter Lend USDC`), US 3-month Treasury bills (`^IRX`), CEX perpetual funding (`Binance`, `Bybit`), dated quarterly `COIN-M` SOL futures (`SOLUSD_261225`, `SOLUSD_270326`), and secondary-market LST peg dynamics (`BNSOLSOL`).

### Summary of Findings

| Hypothesis | Empirical Test & Sample | Headline Result |
|---|---|---|
| **H1 (Perp CIP Wedge)** | $N = 501$ days (Aug 2025 – Dec 2026) | Unstaked CIP fails by **$-3.97\%$ p.a.** ($p = 1.52 \times 10^{-9}$). `Save USDC` passes 1-for-1 into `SOLUSDT` funding ($\beta = +1.058$, $p = 0.0070$); `JitoSOL` APY enters negatively ($\beta = -2.916$, $p = 0.0535$). |
| **H2 (Dated Quarterly Basis)** | `SOLUSD_261225` ($N=176$) & `SOLUSD_270326` ($N=87$) | Dated basis loads $+0.972$ on `Save USDC` ($p = 0.0007$, $R^2 = 0.4122$) and $-1.856$ on `JitoSOL` ($p = 0.0213$ on Dec26), without cointegrating with daily perp spikes. |
| **H3 (Lending Equilibrium)** | $N = 635$ days (Mar 2025 – Dec 2026) | `JitoSOL` beats `Kamino SOL` by **$+0.97\%$ p.a.** ($p = 5.64 \times 10^{-23}$, $82.2\%$ of days). `Save USDC` has compressed to T-bill parity ($-0.05\%$, $p = 0.46$). |
| **H4 (LST Peg Stress)** | $N = 663$ days (`BNSOLSOL` on Binance) | Calm-market mean excess return $+0.02\text{ bps/day}$ ($p = 0.97$). De-pegged **$-228.5\text{ bps}$** on Oct 10, 2025 (`SOL` $-15.91\%$) and recovered in 72 hours. |

---

## Key Figures

![Perpetual Carry vs CIP Benchmarks](figures/fig1_h1_cip_wedge.png)
![Dated Quarterly Basis vs Staked CIP](figures/fig2_h2_dated_basis.png)

---

## Quickstart & Replication

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -v
python run_all.py
```

---

## Disclaimer
The views, code, and empirical analysis in this repository are solely those of the author in an independent research capacity and do not represent those of any current or former employer.
