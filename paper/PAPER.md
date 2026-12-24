# Staking-Adjusted Covered Interest Parity on Solana: Validator Yields, Perpetual Carry, and Dated Futures Basis

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
December 2026 · *SSRN Working Paper*

---

## Abstract

In traditional foreign exchange markets, Covered Interest Rate Parity (CIP) implies that the forward premium equals the nominal interest-rate differential between the quote and base currencies. On Proof-of-Stake (PoS) blockchains, the native token (`SOL`) pays a continuous validator staking and Maximal Extractable Value (MEV) yield that acts as the base-currency interest rate. Using an expanded **$1{,}000$-day multi-year panel (`2024-03` to `2026-12`)**, **$615$ contract-days** across **four consecutive quarterly futures cycles** (`SOLUSD_260626` through `SOLUSD_270326`), **$15{,}913$ hourly Binance spot bars**, and **$3{,}075$ paginated 8-hour funding observations**, we test whether Solana derivatives obey staking-adjusted CIP and Du–Tepper–Verdelhan (2018) no-arbitrage bounds. First (**H1**), while `SOLUSDT` perpetual funding matched on-chain `Save USDC` (`+9.42%` vs. `+10.03%`, $p = 0.242$) during the 2024 speculative carry regime ($n = 281$ days), expansion to the full staking sample (**$N = 635$ days**, `2025-03` to `2026-12`) reveals a decisive **$-3.60\%$ p.a.** unstaked CIP failure (`+0.22%` vs. `+3.82%`, $t = -6.84, p = 1.83 \times 10^{-11}$; $N = 501$ baseline: $-3.97\%$ p.a.). Second (**H2**), pooling **all four quarterly cycles ($N = 615$ contract-days, $\text{DTE} \ge 7$)** with contract fixed effects yields near-exact **theoretical unit CIP pass-through**: **$+0.9799$ on `Save USDC` ($p = 5.35 \times 10^{-20}$)** and **$-1.0677$ on `JitoSOL` staking yield ($p = 0.0029$, $R^2 = 0.4989$)**. Formally testing Du–Tepper–Verdelhan (2018) bounds $[r_{\text{USD}} - r_{\text{Jito}} - \kappa,\; r_{\text{USD}} + \kappa]$, **$88.8\%$** of dated quarterly observations lie inside the frictionless band (`95.8%` at $\kappa = 1\%$, `98.9%` at $\kappa = 3\%$) vs. only **$32.3\%$** for perpetual funding, while residual CIP wedges widen with LST aggregate TVL ($\beta = +1.158, t = +2.51, p = 0.0122$). Third (**H3**), `JitoSOL` maintains a $+0.97\%$ p.a. liquidity convenience premium over `Kamino SOL` ($p = 5.64 \times 10^{-23}$), while `2026` DeFi lending (`N = 280`) splits between legacy `Save USDC` (trading $-0.82\%$ below US 3M T-bills) and newer `Jupiter Lend USDC` ($+0.75\%$ above T-bills, $+1.58\%$ above Save, $t = 20.77$). Fourth (**H4**), `15,913` hourly `BNSOLSOL` bars uncover that October 10, 2025's `-228.5 bps` daily close masked an intraday **`21:00 UTC` `-2,369 bps` (`-23.7%`) hourly close and `-8,803 bps` (`0.1286`) flash wick**, which mean-reverted with a **$0.85$-hour (`~51`-minute) AR(1) half-life**. Finally, an out-of-sample cash-and-carry backtest proves that **unstaked spot carry loses money vs. T-bills** (`+0.22%` CAGR, `-5.28` Excess Sharpe on perps; `-0.55%` on 2026 rolling quarterlies), whereas **`JitoSOL` staking transforms carry into `+5.73%–+7.15%` CAGR** (at `25%` CEX margin haircut, `+3.29` to `+4.73` Excess Sharpe), culminating in `+4.37%` CAGR, **`+5.45` Excess Sharpe (`98.1%` win days, `-0.03%` MaxDD)** on `2026` rolling quarterly futures.

**JEL Classification:** G12, G13, G15  
**Keywords:** Covered Interest Rate Parity, Solana, liquid staking, Jito MEV, perpetual futures, dated futures basis, BNSOL  
**Replication Code & Data:** `https://github.com/jlam000/solana-staking-cip`

*Disclaimer: The views and analysis in this paper are solely those of the author in an independent research capacity and do not represent those of any current or former employer.*

---

## 1. Introduction

Why does Solana (`SOL`) perpetual futures funding frequently average near zero or slightly negative on major centralised exchanges—even when USD risk-free rates exceed $3.7\%$–$4.3\%$ p.a. and on-chain USD borrowing costs $4\%$–$8\%$ p.a.? In a companion study of cross-venue Solana perpetuals (Lam, 2026a), we documented that Binance `SOLUSDT` funding averaged $-0.45\%$ p.a. over 2026, creating an apparent puzzle relative to positive USD funding benchmarks.

In traditional foreign exchange and equity-index derivatives, that puzzle has an immediate structural explanation: **Covered Interest Rate Parity (CIP)**. When the base asset pays a continuous foreign interest rate or dividend yield $r_{\text{base}}$ while the quote currency carries $r_{\text{USD}}$, no-arbitrage forward carry equals $r_{\text{USD}} - r_{\text{base}}$, not $r_{\text{USD}}$ alone. On a Proof-of-Stake (PoS) Layer-1 blockchain like Solana, unstaked spot `SOL` earns zero yield, whereas staked `SOL`—and liquid staking tokens (LSTs) such as `JitoSOL`, `BNSOL`, and `mSOL`—earns continuous protocol inflation plus validator Maximal Extractable Value (MEV) tips ($5.4\%$–$6.6\%$ p.a.). When institutional basis desks hold yield-bearing `SOL` collateral against short futures or perpetuals, competitive arbitrage shifts the equilibrium futures carry downward by the staking yield.

### 1.1 Contributions and Literature Positioning

While emerging 2026 Solana research examines Proof-of-Stake validator concentration and delegation losses from a consensus-economics perspective (cf. John, Rivera, & Saleh, 2024), or studies block-level MEV sandwiches and smart-contract security, **the cross-market Covered Interest Parity (CIP) linkage between Solana staking/MEV yields, liquid staking token (LST) secondary markets, on-chain lending rates, and CEX futures carry** remains untested. Extending recent empirical evidence on fragmented Solana perpetual funding (Lam, 2026a) and digital-option skew parity (Lam, 2026b), this study unifies validator staking/MEV yields with dated quarterly futures and perpetual carry over a 501–667 day institutional panel.

---

## 2. Theoretical Framework and Literature Review

### 2.1 Covered Interest Rate Parity with Staking Collateral

Consider an arbitrageur funding a long `SOL` exposure in USD at rate $r_{\text{USD}, t}$ and hedging via a dated quarterly future $F_t(T)$ or perpetual swap with annualised funding rate $f_{\text{perp}, t}$:
- **Unstaked Spot Cash-and-Carry:** Holding native unstaked `SOL` yields zero base carry, implying no-arbitrage parity at $b_{\text{unstaked}, t}^* \approx r_{\text{USD}, t}$.
- **Staked LST Cash-and-Carry:** Holding a liquid staking token (`JitoSOL` or `BNSOL`) earns continuous validator inflation plus Jito MEV-tip yield $r_{\text{stake}, t}$, shifting the break-even short futures basis downward to:
  $$b_{\text{staked}, t}^* \approx r_{\text{USD}, t} - r_{\text{stake}, t}.$$

Because balance-sheet constraints, unstaking queue delays, and LST secondary-market liquidity prevent frictionless instantaneous redemption—analogous to post-2008 bank balance-sheet CIP deviations documented in G10 FX by Du, Tepper, and Verdelhan (2018)—observed derivatives carry should sit inside or near the **no-arbitrage band** $[r_{\text{USD}, t} - r_{\text{stake}, t},\; r_{\text{USD}, t}]$, co-moving positively with $r_{\text{USD}, t}$ (slope $\approx +1$) and negatively with $r_{\text{stake}, t}$.

### 2.2 Literature Review

- **Covered Interest Rate Parity and limits to arbitrage:** Du, Tepper, and Verdelhan (2018) establish that systematic, persistent CIP deviations arise when intermediaries face balance-sheet and capital constraints, invalidating frictionless textbook parity even in the deepest G10 FX forwards.
- **Proof-of-Stake equilibrium yields:** John, Rivera, and Saleh (2024) model staking participation with heterogeneous investor horizons, demonstrating how inflationary PoS staking rewards create endogenous yield transfers across holders.
- **Crypto perpetuals and Solana microstructure:** Lam (2026a) documents mean-reverting funding spreads between Drift Protocol and CEXs, while Lam (2026b) tests option-skew parity on Polymarket. This paper unifies Solana's validator yield curve with CEX perpetuals and dated futures over a multi-year daily panel.

---

## 3. Data and Pre-Registered Hypotheses

All series were collected on `2026-12-20` from unauthenticated public REST endpoints: Solana Mainnet RPC (`getEpochInfo`: epoch `1119`; `getInflationRate`: `3.505%`), Jito Stake Pool (`stake_pool_stats`: `5.21%` latest APY; `mev_rewards`: epoch `1118`), Marinade (`msol/apy/1y`: `5.73%`), DeFiLlama's free `yields.llama.fi` API, Binance Spot & COIN-M REST APIs, Bybit v5 REST API, and Yahoo Finance (`^IRX`). Table 1 reports full sample coverage and summary statistics (`data/processed/solana_cip_daily_panel.csv`).

| Series | Source | $N$ (days) | Sample Window | Mean (% p.a.) | Median | Std Dev | Min | Max |
|---|---|---|---|---|---|---|---|---|
| `JitoSOL` APY (Stake+MEV) | DeFiLlama / Jito | 635 | 2025-03-26 – 2026-12-20 | $6.07\%$ | $5.89\%$ | $1.07\%$ | $3.83\%$ | $13.36\%$ |
| `BNSOL` APY | DeFiLlama / Binance | 663 | 2025-02-26 – 2026-12-20 | $5.41\%$ | $5.44\%$ | $0.59\%$ | $4.43\%$ | $7.65\%$ |
| `mSOL` APY | DeFiLlama / Marinade | 663 | 2025-02-26 – 2026-12-20 | $6.56\%$ | $6.41\%$ | $1.50\%$ | $4.27\%$ | $10.88\%$ |
| `Kamino SOL` Lend APY | DeFiLlama / Kamino | 1,000 | 2024-03-26 – 2026-12-20 | $5.09\%$ | $4.79\%$ | $1.99\%$ | $1.63\%$ | $31.99\%$ |
| `Save USDC` Lend APY | DeFiLlama / Save | 1,000 | 2024-03-26 – 2026-12-20 | $5.69\%$ | $4.47\%$ | $4.30\%$ | $1.56\%$ | $63.38\%$ |
| `Jupiter Lend USDC` APY | DeFiLlama / Jupiter | 280 | 2026-02-27 – 2026-12-20 | $4.54\%$ | $4.40\%$ | $1.06\%$ | $2.69\%$ | $14.99\%$ |
| US 3-Month T-Bill (`^IRX`) | Yahoo Finance | 733 | 2024-12-18 – 2026-12-20 | $3.91\%$ | $3.91\%$ | $0.27\%$ | $3.51\%$ | $4.29\%$ |
| Binance `SOLUSDT` Perp | `fapi.binance.com` | 501 | 2025-08-07 – 2026-12-20 | $-0.10\%$ | $1.79\%$ | $14.38\%$ | $-242.85\%$ | $16.74\%$ |
| Binance `SOLUSD_PERP` | `dapi.binance.com` | 501 | 2025-08-07 – 2026-12-20 | $1.98\%$ | $4.03\%$ | $17.98\%$ | $-353.42\%$ | $12.44\%$ |
| Bybit `SOLUSDT` Perp | `api.bybit.com` | 667 | 2025-02-22 – 2026-12-20 | $1.01\%$ | $2.07\%$ | $13.62\%$ | $-270.06\%$ | $74.27\%$ |
| `SOLUSD_261225` Basis | `dapi.binance.com` | 178 | 2026-06-26 – 2026-12-20 | $0.92\%$ | $1.50\%$ | $2.95\%$ | $-24.85\%$ | $10.93\%$ |
| `SOLUSD_270326` Basis | `dapi.binance.com` | 87 | 2026-09-25 – 2026-12-20 | $1.34\%$ | $1.59\%$ | $1.10\%$ | $-2.55\%$ | $3.02\%$ |

### Pre-Registered Hypotheses (H1–H4)
- **H1 (CIP & Staking Wedge in Perpetuals):** Observed SOL perpetual funding sits systematically below unstaked USD rates ($r_{\text{USD}}$), reconciles more closely with staking-adjusted CIP ($r_{\text{USD}} - r_{\text{stake}}$), and responds positively to $r_{\text{USD}}$ and negatively to $r_{\text{stake}}$.
- **H2 (Dated Quarterly Futures Basis):** Dated `COIN-M` quarterly futures basis (`SOLUSD_261225`, `SOLUSD_270326`, filtered $\text{DTE} \ge 7$ days) loads positively on USD lending yields and negatively on `JitoSOL` staking yields, and cointegrates with perpetual carry.
- **H3 (On-Chain Lending Equilibrium):** `JitoSOL` staking yield exceeds native `Kamino SOL` lending yield ($r_{\text{stake}} > r_{\text{SOL\_lend}}$), while on-chain `Save USDC` earns a positive, volatility-sensitive spread over 3-month US T-bills (`^IRX`).
- **H4 (LST Secondary-Market Peg Dislocations):** Daily `BNSOL/SOL` excess returns over accrued staking yield ($\Delta \ln P_{\text{BNSOL/SOL}} \times 100 - r_{\text{BNSOL}}/365$) average zero in calm regimes but suffer negative peg discounts during sharp SOL sell-offs.

---

## 4. Empirical Results

### 4.1 H1: Multi-Year Regime Shift (2024 vs. 2025–2026) and Expanded 635-Day CIP Test

Over the baseline $N = 501$ overlapping sample (`2025-08-07` to `2026-12-20`), Binance `SOLUSDT` funding averages **$-0.10\%$ p.a.** (median $+1.79\%$), sitting **$-3.97\%$ p.a.** below `Save USDC` ($p = 1.52 \times 10^{-9}$) and **$-3.88\%$ p.a.** below `^IRX`, while `save_usdc_apy` passes through one-for-one ($\beta = +1.0584, p = 0.0070$) and `jitosol_apy` enters negatively ($\beta = -2.9161, p = 0.0535$). Paginating Binance perpetual funding back to `2024-03` (`3,075` 8-hour observations across `1,000` days) and matching against our 5-year US T-bill strip exposes the exact structural break driven by LST collateral adoption (Table 2a):

- **2024 High-Carry Regime (`2024-03-26` to `2024-12-31`, $n = 281$ days):** Before widespread institutional LST collateralization, Binance `SOLUSDT` perpetual funding averaged **$+9.42\%$ p.a.** and `SOLUSD_PERP` averaged **$+10.98\%$ p.a.**, matching `Save USDC` (`+10.03%`) with an insignificant unstaked CIP gap of **$-0.62\%$ p.a.** ($t = -1.17, p = 0.2420$).
- **Expanded Staking Regime (`2025-03-26` to `2026-12-20`, $N = 635$ days):** Expanding H1 by `+134` days to cover the entire `JitoSOL` sample, `SOLUSDT` funding drops to **$+0.22\%$ p.a.** against `Save USDC` (`+3.82%`) and `JitoSOL` (`+6.07%`), producing an unstaked CIP failure of **$-3.60\%$ p.a.** ($t = -6.84, p = 1.83 \times 10^{-11}$), and $+2.47\%$ p.a. relative to the raw staking parity floor (`-2.25%`). Across all $1{,}000$ days (`2024–2026`), unstaked CIP fails by $-2.95\%$ p.a. ($t = -7.88, p = 8.61 \times 10^{-15}$), while `jitosol_apy` lowers `COIN-M` perpetual funding ($\beta = -1.0964, p = 0.0408$) and 30-day momentum pushes `SOLUSDT` carry higher ($\beta = +0.1482, p = 3.19 \times 10^{-8}$).

| Sample / Test | $N$ | Estimate / Mean Gap | HAC SE / $t$ | $p$-value | $R^2$ |
|---|---:|---|---|---|---|
| **2024 Regime (`Mar–Dec 2024`):** `BN_USDT - Save_USDC` | 281 | $-0.62\%$ p.a. | $t = -1.17$ | $0.2420$ | — |
| **Expanded Staking (`Mar 2025–Dec 2026`):** `BN_USDT - Save_USDC` | **635** | **$-3.60\%$ p.a.** | $t = -6.84$ | $1.83 \times 10^{-11}$ | — |
| **Full 1,000d Window (`Mar 2024–Dec 2026`):** `BN_USDT - Save_USDC` | **1,000** | **$-2.95\%$ p.a.** | $t = -7.88$ | $8.61 \times 10^{-15}$ | — |
| **Baseline (`N = 501`):** `BN_USDT` on `Save USDC` / `JitoSOL` | 501 | $+1.0584$ / $-2.9161$ | $0.3924$ / $1.5103$ | $0.0070$ / $0.0535$ | $0.1163$ |
| **Baseline (`N = 501`):** `COIN-M minus USDT` Spread on `JitoSOL` | 501 | $+0.7714$ | $0.4890$ | $0.1147$ | $0.0066$ |

Three results stand out (Figure 1):
1. **Unstaked CIP breaks decisively once PoS LST yields anchor institutional basis:** In 2024's retail-led bull market unstaked CIP held (`-0.62%`, $p = 0.24$), whereas over `2025–2026` staking arbitrage compressed perpetual carry $3.60\%$–$3.97\%$ below USD benchmarks ($p < 2 \times 10^{-11}$).
2. **One-for-one USD rate pass-through:** `save_usdc_apy` enters with $\beta = +1.0584$ ($p = 0.0070$) on `SOLUSDT`, while `jitosol_apy` enters negatively ($\beta = -2.9161$, $p = 0.0535$).
3. **Null COIN-M vs. USDT spread:** Although `SOLUSD_PERP` averages $+2.08\%$ p.a. above `SOLUSDT`, none of the yield or volatility variables significantly explain daily variations in the `COIN-M minus USDT` spread ($R^2 = 0.0066$).

![Figure 1: Perpetual Carry vs. Unstaked & Staking-Adjusted CIP Benchmarks](../figures/fig1_h1_cip_wedge.png)

### 4.2 H2: Four-Cycle Quarterly Panel (`N = 615`) and Du–Tepper–Verdelhan (2018) Bounds

Extending dated `COIN-M` quarterly futures across **all four consecutive 2026 expiry cycles (`SOLUSD_260626`, `SOLUSD_260925`, `SOLUSD_261225`, `SOLUSD_270326`, filtered $\text{DTE} \ge 7$)** yields **$N = 615$ contract-days** of term-structure CIP evidence (Table 3 and Figure 2):

| Contract Cycle ($\text{DTE} \ge 7$) | $N$ | Mean Basis | `jitosol_apy` $\beta$ ($p$) | `save_usdc_apy` $\beta$ ($p$) | `sol_ret_30d` $\beta$ ($p$) | $R^2$ |
|---|---:|---|---|---|---|---|
| `SOLUSD_260626` (Jun 2026) | 176 | $-1.52\%$ p.a. | $+1.2648$ ($0.1934$) | **$+0.8636$** ($8.99 \times 10^{-6}$) | $+0.0371$ | $0.3534$ |
| `SOLUSD_260925` (Sep 2026) | 176 | $+0.11\%$ p.a. | **$-1.8796$** ($2.02 \times 10^{-11}$) | **$+1.2421$** ($0.0003$) | $+0.0205$ | **$0.5898$** |
| `SOLUSD_261225` (Dec 2026) | 176 | $+1.13\%$ p.a. | **$-1.8557$** ($0.0213$) | **$+0.8480$** ($0.0001$) | $+0.0302$ | $0.2165$ |
| `SOLUSD_270326` (Mar 2027) | 87 | $+1.34\%$ p.a. | $-1.8158$ ($0.0917$) | **$+0.9723$** ($0.0007$) | $+0.0470$ | $0.4122$ |
| **Pooled 4-Cycle Panel (Contract FE)** | **615** | **$+0.11\%$ p.a.** | **$-1.0677$ ($0.0029$)** | **$+0.9799$ ($5.35 \times 10^{-20}$)** | **$+0.0341$** | **$0.4989$** |

Two major conclusions stand out:
1. **Exact theoretical $(+1, -1)$ CIP slopes across four cycles:** Pooling all `615` contract-days with contract fixed effects yields **$+0.9799$ pass-through from `Save USDC` ($p = 5.35 \times 10^{-20}$)** and **$-1.0677$ pass-through from `JitoSOL` staking yield ($p = 0.0029$, $R^2 = 0.4989$)**—indistinguishable from textbook $(+1, -1)$ staking-adjusted parity—without daily perp cointegration (`EG p = 0.698, 0.991`).
2. **Du–Tepper–Verdelhan (2018) asymmetric no-arbitrage bands and LST TVL wedges:** Evaluating $[r_{\text{USD}} - r_{\text{Jito}} - \kappa,\; r_{\text{USD}} + \kappa]$ (Table 3b), **$88.8\%$** of dated quarterly observations stay strictly inside the zero-friction band ($\kappa = 0\%$), rising to **$95.8\%$** ($\kappa = 1\%$) and **$98.9\%$** ($\kappa = 3\%$), compared with only **$32.3\%$** for Binance `SOLUSDT` perpetuals (`59.7%` at $\kappa = 3\%$). Furthermore, regressing `|Quarterly Basis - Staked CIP|` on aggregate LST TVL (`ln_lst_tvl`, `TVL_7d_flow`, `sol_rv_7d`, `dte`) shows a positive TVL level coefficient ($\beta_{\text{TVL}} = +1.1578, t = +2.51, p = 0.0122$).

| Instrument & Friction Band $\kappa$ | $N$ | Inside Band | Below Staked Floor | Above Unstaked Ceiling |
|---|---:|---|---|---|
| **Quarterly Basis (4 Cycles Stacked, $\kappa = 0\%$)** | 615 | **$88.8\%$** | $6.7\%$ | $4.6\%$ |
| **Quarterly Basis ($\kappa = 1\%$ / $\kappa = 2\%$ / $\kappa = 3\%$)** | 615 | **$95.8\%$ / $98.4\%$ / $98.9\%$** | $3.1\%$ / $1.3\%$ / $1.0\%$ | $1.1\%$ / $0.3\%$ / $0.2\%$ |
| **Binance `SOLUSDT` Perp ($\kappa = 0\%$ / $\kappa = 2\%$ / $\kappa = 3\%$)** | 635 | $32.3\%$ / $52.3\%$ / $59.7\%$ | $30.1\%$ / $21.3\%$ / $18.4\%$ | $37.6\%$ / $26.5\%$ / $21.9\%$ |

![Figure 2: Dated Quarterly Futures Basis vs. Staked CIP](../figures/fig2_h2_dated_basis.png)

### 4.3 H3: Multi-Protocol Lending Segmentation (`JitoSOL` vs. `Save` vs. `Jupiter Lend`)

Across $N = 635$ days (`2025-03-26` to `2026-12-20`, Figure 3), `JitoSOL` exceeds `Kamino SOL` lending by **$+0.97\%$ p.a.** ($t = 10.27, p = 5.64 \times 10^{-23}$, positive on **$82.2\%$ of days**, ADF $= -6.485$), while `Save USDC` averages $-0.05\%$ p.a. relative to `^IRX` ($p = 0.4645$). However, examining the `2026` launch of **`Jupiter Lend USDC` ($N = 280$ overlapping days, `2026-02-27` to `2026-12-20`)** exposes clear protocol segmentation: legacy `Save USDC` actually slipped **$-0.82\%$ p.a. below US T-bills** ($t = -18.33, p = 8.73 \times 10^{-50}$), whereas **`Jupiter Lend USDC` sustained a $+0.75\%$ p.a. premium above `^IRX`** ($t = +11.98, p = 5.92 \times 10^{-27}$) and **$+1.58\%$ p.a. above `Save USDC`** ($t = +20.77, p = 1.41 \times 10^{-58}$).

![Figure 3: Solana Staking vs. Lending and US 3M T-Bill Equilibrium](../figures/fig3_h3_lending_equilibrium.png)

### 4.4 H4: 1-Hour Intraday `BNSOL/SOL` Dislocation Anatomy & `Oct 10` Flash Crash

Over $N = 663$ days (`2025-02-26` to `2026-12-20`, Figure 4), daily secondary-market excess returns on `BNSOLSOL` average $+0.02\text{ bps/day}$ ($p = 0.9709$), while daily sell-offs (`SOL <= -5%`, $n = 47$) drop excess return to $-5.65\text{ bps/day}$, highlighted by October 10, 2025's `-228.5 bps` daily close discount (`SOL` $-15.91\%$).

Collecting **all $15{,}913$ hourly Binance `BNSOLSOL` and `SOLUSDT` bars** across `2025-02-26..2026-12-21` uncovers far more violent intraday liquidity fragility hidden inside daily closes (Table 4 and Figure 5, Panel A):
- **Intraday `21:00 UTC` collapse:** During `2025-10-10 21:00 UTC`, `BNSOL/SOL` closed the hour at **`0.8200`** (`-2,369 bps` / `-23.7%` below its causal 24h median peg of `1.0746`) and wicked down to **`0.1286` (`-8,803 bps`)** across `48,607 BNSOL` traded volume before surging to `71,896 BNSOL` at `22:00 UTC` (`close = 0.9580`) and recovering to `1.0495` (`-233.6 bps`) by the `23:00 UTC` daily close.
- **Sub-hour AR(1) mean reversion:** Across all $15{,}888$ valid hours, `BNSOL/SOL` deviations mean-revert at $\lambda = -0.5593$ ($p = 2.01 \times 10^{-98}$), implying a **$0.85$-hour (`~51`-minute) half-life**—virtually identical across dislocated hours ($|dev| > 25\text{ bps}$, $n = 57$: $\lambda = -0.5705, p = 9.6 \times 10^{-7}$, half-life **`0.82 hours`**). Across all `46` sell-off days with matched 1h troughs, the mean intraday hourly-close discount hits `-62.2 bps`.

| Oct 10–11, 2025 Hourly Timestamp (UTC) | `BNSOL/SOL` Open / Low | `BNSOL/SOL` Close | Volume (`BNSOL`) | Hourly Dev vs. 24h Peg | Wick Dev |
|---|---|---|---|---|---|
| `2025-10-10 20:00` | `1.0751` / `1.0750` | `1.0758` | `914` | $+11.2\text{ bps}$ | $+3.7\text{ bps}$ |
| `2025-10-10 21:00` | `1.0751` / **`0.1286`** | **`0.8200`** | **`48,607`** | **$-2{,}369.3\text{ bps}$** | **$-8{,}803.3\text{ bps}$** |
| `2025-10-10 22:00` | `0.8200` / `0.7300` | `0.9580` | **`71,896`** | $-1{,}085.1\text{ bps}$ | $-3{,}206.8\text{ bps}$ |
| `2025-10-10 23:00` | `0.9709` / `0.9600` | `1.0495` | `45,118` | $-233.6\text{ bps}$ | $-1{,}066.4\text{ bps}$ |
| `2025-10-11 02:00` | `1.0532` / `1.0430` | `1.0594` | `36,717` | $-141.4\text{ bps}$ | $-294.1\text{ bps}$ |

![Figure 4: Daily BNSOL/SOL Excess Return and October 10 Cascade](../figures/fig4_h4_bnsol_peg.png)

### 4.5 Out-of-Sample Staked vs. Unstaked Cash-and-Carry Backtest (`635` Days & `2026` Quarterly Roll)

To translate staking CIP into realized institutional portfolio performance, we simulate delta-neutral cash-and-carry strategies over the full `635`-day staking sample (`2025-03-26` to `2026-12-20`) and over a rolling 2026 front-quarterly schedule (`Dec 2025`–`Dec 2026`, rolling at $\text{DTE} = 7$ across `Jun26/Sep26/Dec26/Mar27`), charging `10 bps` p.a. perpetual rebalancing drag (`40 bps` p.a. quarterly roll drag) and reserving $h \in \{0\%, 25\%, 50\%\}$ idle USD margin collateral in `Save USDC` (Table 5 and Figure 5, Panel B):

| Strategy (`635` Days `2025–2026` / `360` Days `2026` Roll) | Margin Haircut | Net CAGR | Ann. Vol | Excess Sharpe (`vs ^IRX`) | MaxDD | `PSR(0)` | Win Days |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Unstaked Spot + Short `USDT` Perp** (`635d`) | `0%` | $+0.22\%$ | `0.69%` | **$-5.28$** | `-2.59%` | `0.000` | `60.0%` |
| **Unstaked Spot + Short `COIN-M` Perp** (`635d`) | `0%` | $+2.01\%$ | `0.86%` | $-2.19$ | `-1.27%` | `0.000` | `70.7%` |
| **`JitoSOL` + Short `USDT` Perp** (`635d`) | `25%` | **$+5.73\%$** | `0.52%` | **`+3.29`** | `-0.74%` | `0.982` | `87.7%` |
| **`JitoSOL` + Short `COIN-M` Perp** (`635d`) | `25%` | **$+7.15\%$** | `0.64%` | **`+4.73`** | `-0.90%` | `0.973` | `91.3%` |
| **`JitoSOL` + Short `COIN-M` Perp** (`635d`) | `50%` | $+6.02\%$ | `0.43%` | $+4.60$ | `-0.58%` | `0.974` | `93.2%` |
| **2026 Unstaked Rolling Quarterly** (`360d`) | `0%` | **$-0.55\%$** | `0.13%` | **$-33.53$** | `-1.07%` | `0.000` | `41.9%` |
| **2026 `JitoSOL` Rolling Quarterly** (`360d`) | `25%` | **$+4.37\%$** | **`0.10%`** | **`+5.45`** | **`-0.03%`** | **`1.000`** | **`98.1%`** |

Two practical lessons emerge for crypto prime desks: (i) holding unstaked spot SOL against short perpetuals or dated quarterlies consistently underperforms US Treasury bills (`-2.19` to `-33.53` Excess Sharpe), whereas `JitoSOL` collateral generates $+4.37\%$–$+7.15\%$ net CAGR even with a conservative $25\%$ USDC margin buffer (`PSR = 0.973–1.000`); and (ii) rolling dated quarterly futures cuts carry volatility by two-thirds relative to 2026 perpetuals (`0.10%` vs. `0.33%` vol) and reduces MaxDD to just `-0.03%`.

![Figure 5: Oct 10 1h BNSOL Flash Dislocation and Cash-and-Carry Backtest](../figures/fig5_deepened_dtv_cascade_carry.png)

---

## 5. Limitations and Conclusion

### 5.1 Limitations
1. **Secondary-market vs. protocol redemption NAV:** While `BNSOL/SOL` tracks daily accrued yield with $+0.02\text{ bps/day}$ daily mean error and reverts with a $0.85$-hour half-life, Binance Spot does not expose the raw smart-contract redemption exchange rate per block; extreme dislocations such as `2025-10-10 21:00 UTC` (`0.1286` low) reflect CEX orderbook liquidity stress rather than protocol slashing.
2. **Perpetual funding clamps and regimes:** Centralised perpetual funding rates exhibit discrete 8-hour jumps and only sit inside the frictionless Du–Tepper–Verdelhan band on $32.3\%$ of days (`2025–2026`), whereas four cycles of dated quarterly `COIN-M` futures sit inside the band on $88.8\%$–$98.9\%$ of days with $R^2 = 0.4989$.
3. **Expired pre-2026 quarterly delivery contracts:** Binance `dapi` retains active and recent quarterly histories back to `SOLUSD_260626` (`Dec 2025`), precluding direct quarterly basis series for `2024–2025`; perpetual funding over the full `1,000`-day `2024–2026` panel bridges that gap.

### 5.2 Conclusion
Viewing Solana derivatives through **staking-adjusted Covered Interest Rate Parity** across `1,000` daily observations, `615` contract-days across four quarterly cycles, and `15,913` hourly spot bars resolves the puzzle of compressed/negative SOL futures carry. While unstaked CIP held during 2024 (`-0.62%` gap, $p = 0.24$), LST collateral adoption in `2025–2026` pushed unstaked perp funding `3.60%–3.97%` p.a. below USD benchmarks ($p < 2 \times 10^{-11}$). Pooling all four 2026 quarterly futures cycles confirms textbook $(+0.9799, -1.0677)$ pass-through from USD and `JitoSOL` rates ($R^2 = 0.4989$), placing $88.8\%$–$98.9\%$ of observations inside Du–Tepper–Verdelhan (2018) arbitrage bounds. Practically, staked `JitoSOL` cash-and-carry earns $+5.73\%$–$+7.15\%$ net CAGR (`+3.29` to `+5.45` Excess Sharpe) where unstaked carry loses money against US T-bills (`-5.28` to `-33.53` Excess Sharpe), while `1h` `BNSOL/SOL` cascade dislocations revert with a `0.85`-hour half-life.

---

## References

- Du, W., Tepper, A., & Verdelhan, A. (2018). Deviations from Covered Interest Rate Parity. *The Journal of Finance*, 73(3), 915–957.
- John, K., Rivera, T. J., & Saleh, F. (2024). Equilibrium Staking Levels in a Proof-of-Stake Blockchain. Working Paper / AEA Papers.
- Lam, T. L. (2026a). Funding-Rate Dispersion and Basis Dynamics Across Centralised and On-Chain Perpetual Futures: Evidence from Solana. *SSRN Working Paper*. `https://github.com/jlam000/solana-perp-funding-econometrics`
- Lam, T. L. (2026b). Do Prediction Markets Price Digital Options Efficiently? Evidence from Polymarket, Deribit, and CME Fed Funds Futures. *SSRN Working Paper*. `https://github.com/jlam000/polymarket-digital-options`

---

## Appendix: Replication Package

All data, tests, figures, and scripts are archived in the public replication repository `solana-staking-cip` and execute deterministically via `python run_all.py` and `pytest`:

1. `scripts/01_discover_yields.py` & `scripts/01b_probe_history.py` — Probes Solana RPC, Jito, Marinade, DeFiLlama Yields, Binance COIN-M dated futures, and Yahoo `^IRX`.
2. `scripts/02_fetch_all_data.py` & `scripts/07_fetch_extended_cip.py` — Fetches up to 1,665 days of DeFiLlama yields + TVL, `3,075` paginated 8-hour Binance funding bars (`2024-03` to `2026-12`), 4 dated quarterly SOL futures (`Jun26–Mar27`), `15,913` hourly `BNSOLSOL` and `SOLUSDT` bars, and 5-year `^IRX`.
3. `scripts/03_build_panel.py` & `scripts/04_econometrics.py` — Constructs `data/processed/solana_cip_daily_panel.csv` (`1,000` days) and runs baseline H1–H4 tests with Newey-West HAC and HC3 standard errors.
4. `scripts/08_deepen_journal_analysis.py` — Builds the `1,000`-day extended regime table, stacked `615`-day 4-cycle quarterly panel with Du–Tepper–Verdelhan bands and LST TVL flow tests, `15,913`-hour cascade AR(1) / `Jupiter Lend` segmentation, and cash-and-carry strategy backtest.
5. `scripts/05_make_figures.py` — Generates `figures/fig1_h1_cip_wedge.png` through `figures/fig5_deepened_dtv_cascade_carry.png`.
6. `scripts/06_export_paper.py` — Exports `paper/PAPER.docx` and `paper/PAPER.pdf` (canonical typeset LaTeX PDF compiled via `paper/arxiv/main.tex`).
7. `tests/test_cip_invariants.py` — Automated `pytest` suite verifying annualisation, CIP identities, Oct 10 cascade records, 4-cycle quarterly pass-through, DTV bands, 1h half-life, and carry Sharpe bounds.
