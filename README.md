# Staking-Adjusted Covered Interest Parity on Solana: Validator Yields, Perpetual Carry, and Dated Futures Basis

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**Working Paper:** [paper/PAPER.pdf](paper/PAPER.pdf) · [paper/PAPER.md](paper/PAPER.md)  
**JEL Classification:** G12, G13, G15

---

## Overview

This repository tests **Staking-Adjusted Covered Interest Rate Parity (CIP)** on Solana across a `$1,000`-day multi-year panel (`2024-03` to `2026-12`), linking native PoS + Jito MEV yields (`JitoSOL`, `BNSOL`, `mSOL`), on-chain lending (`Kamino SOL`, `Save USDC`, `Jupiter Lend USDC`), US 3M T-bills (`^IRX`), paginated CEX funding (`3,075` 8h observations), four consecutive dated quarterly `COIN-M` futures cycles (`SOLUSD_260626` through `SOLUSD_270326`, $N = 615$ contract-days), and `15,913` hourly `BNSOLSOL` bars.

### Summary of Findings

| Hypothesis | Empirical Test & Sample | Headline Result |
|---|---|---|
| **H1 (Multi-Year Regime & CIP Wedge)** | `281d` (`2024`) vs. `635d` (`2025–2026`) / `1,000d` | Unstaked CIP held in `2024` (`-0.62%`, $p = 0.24$) before LST carry compressed `SOLUSDT` **$-3.60\%$ p.a.** below `Save USDC` over `635` days ($p = 1.83 \times 10^{-11}$). |
| **H2 (4-Cycle Quarterly Panel & DTV Band)** | $N = 615$ (`Jun26–Mar27`, $\text{DTE} \ge 7$) | Pooled FE OLS matches theoretical CIP pass-through: **$+0.9799$ (`Save USDC`, $p = 5.35 \times 10^{-20}$)** and **$-1.0677$ (`JitoSOL`, $p = 0.0029$, $R^2 = 0.4989$)**. **$88.8\%$** (`98.9%` at $\kappa=3\%$) lie inside DTV arbitrage bounds vs. `32.3%` for perps. |
| **H3 (Lending & Issuer Segmentation)** | $635\text{d}$ + $280\text{d}$ (`2026` `Jupiter Lend`) | `JitoSOL` beats `Kamino SOL` by $+0.97\%$ p.a. ($p = 5.64 \times 10^{-23}$); in `2026`, `Jupiter Lend USDC` sustains $+0.75\%$ above T-bills while legacy `Save USDC` sits $-0.82\%$ below. |
| **H4 (1h `BNSOL/SOL` Flash Crash)** | `15,913` hourly bars (`2025–2026`) | `Oct 10, 2025` daily `-228.5 bps` masked a **`21:00 UTC` `-2,369 bps` hourly close (`-8,803 bps` wick)**; full-sample re-peg AR(1) half-life is **$0.85\text{ hours}$**. |
| **Staked vs. Unstaked Carry Backtest** | `635d` Perp + `2026` Rolling Quarterlies | Unstaked spot carry loses vs. T-bills (`-5.28` / `-33.53` ES), while `JitoSOL` (`25%` haircut) earns **`+5.73%–+7.15%` CAGR (`+3.29`–`+5.45` ES, `-0.03%` 2026 MaxDD)**. |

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
