# Staking-Adjusted Covered Interest Parity on Solana: Validator Yields, Perpetual Carry, and Dated Futures Basis

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
December 2026 · *SSRN Working Paper*

---

## Abstract

In traditional foreign exchange markets, Covered Interest Rate Parity (CIP) implies that the forward premium equals the nominal interest-rate differential between the quote and base currencies. On Proof-of-Stake (PoS) blockchains, the native token (`SOL`) pays a continuous validator staking and Maximal Extractable Value (MEV) yield that acts as the base-currency interest rate. Using a multi-year daily panel spanning up to $1{,}000$ days (`2024`–`2026`), we test whether Solana perpetual funding rates, dated quarterly futures basis, on-chain lending rates, and liquid staking token (LST) exchange rates obey staking-adjusted CIP. First (**H1**), over $N = 501$ overlapping days (`2025-08-07` to `2026-12-20`), naive unstaked CIP fails decisively: Binance `SOLUSDT` perpetual funding averages $-0.10\%$ p.a., sitting **$-3.97\%$ p.a.** below on-chain USD lending (`Save USDC`, $3.87\%$, $t = -6.16$, $p = 1.52 \times 10^{-9}$) and **$-3.88\%$ p.a.** below the 3-month US Treasury bill (`^IRX`, $3.78\%$, $p = 2.95 \times 10^{-9}$). Subtracting `JitoSOL` staking-plus-MEV yield ($5.64\%$ p.a.) shifts theoretical parity to $-1.77\%$ p.a., explaining the majority of the structural downward wedge. In Newey-West HAC regressions ($R^2 = 0.1163$), `SOLUSDT` funding exhibits one-for-one pass-through from `Save USDC` ($\beta = +1.0584$, $p = 0.0070$) and a negative staking-yield slope ($\beta_{\text{Jito}} = -2.9161$, $p = 0.0535$), whereas the `COIN-M` minus `USDT` funding spread shows no significant yield sensitivity ($R^2 = 0.0066$). Second (**H2**), dated quarterly `COIN-M` SOL futures provide the sharpest CIP test: `SOLUSD_270326` ($N = 87$ days, $R^2 = 0.4122$) and `SOLUSD_261225` ($N = 176$ days, $R^2 = 0.2165$) exhibit near-unit positive pass-through from `Save USDC` ($\beta = +0.9723$, $p = 0.0007$; $\beta = +0.8480$, $p = 0.0001$) and significant negative pass-through from `JitoSOL` yield ($\beta = -1.8557$, $p = 0.0213$ on `Dec26`), though dated basis does not cointegrate with daily perpetual funding ($p > 0.69$). Third (**H3**), over $N = 635$ days, `JitoSOL` maintains a stationary **$+0.97\%$ p.a.** premium over `Kamino SOL` lending ($t = 10.27$, $p = 5.64 \times 10^{-23}$, positive on $82.2\%$ of days), while `Save USDC` converges to parity with 3-month US T-bills (mean spread $-0.05\%$ p.a., $p = 0.4645$). Fourth (**H4**), across $N = 663$ days, `BNSOL/SOL` secondary-market excess returns average $+0.02\text{ bps/day}$ ($p = 0.9709$) in calm markets, but suffered a **$-228.5\text{ bps}$** dislocation during the October 10, 2025 liquidation cascade (`SOL` $-15.91\%$) before recovering $+222.7\text{ bps}$ over the subsequent 72 hours.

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

### 4.1 H1: Unstaked CIP Fails; Staking-Adjusted CIP Explains Negative SOL Perp Carry

Over the $N = 501$ overlapping daily sample (`2025-08-07` to `2026-12-20`), Binance `SOLUSDT` funding averages **$-0.10\%$ p.a.** (median $+1.79\%$), `SOLUSD_PERP` averages **$+1.98\%$ p.a.** (median $+4.03\%$), and Bybit `SOLUSDT` averages **$+0.18\%$ p.a.** Over the exact same window, `Save USDC` averages $+3.87\%$ p.a., `^IRX` averages $+3.78\%$ p.a., and `JitoSOL` averages $+5.64\%$ p.a., yielding a staking-adjusted CIP parity of **$-1.77\%$ p.a.** (`Save - Jito`) or **$-1.86\%$ p.a.** (`IRX - Jito`).

Table 2 reports the CIP gap tests and Newey-West HAC regressions (`maxlags = 7`).

| Test / Dependent Variable ($N = 501$ Days) | Regressor / Benchmark | Estimate | HAC SE | $t$-stat | $p$-value | $R^2$ |
|---|---|---|---|---|---|---|
| Unstaked CIP Gap (`BN_USDT - Save_USDC`) | Mean Gap | **$-3.97\%$ p.a.** | $0.64\%$ | $-6.16$ | $1.52 \times 10^{-9}$ | — |
| Unstaked CIP Gap (`BN_USDT - IRX`) | Mean Gap | **$-3.88\%$ p.a.** | $0.64\%$ | $-6.04$ | $2.95 \times 10^{-9}$ | — |
| Staked CIP Gap (`BN_USDT - [Save - Jito]`) | Mean Gap | $+1.67\%$ p.a. | $0.64\%$ | $+2.61$ | $0.0094$ | — |
| **HAC OLS:** Binance `SOLUSDT` Funding | `jitosol_apy` | $-2.9161$ | $1.5103$ | $-1.93$ | $0.0535$ | $0.1163$ |
| **HAC OLS:** Binance `SOLUSDT` Funding | `save_usdc_apy` | **$+1.0584$** | $0.3924$ | $+2.70$ | $0.0070$ | $0.1163$ |
| **HAC OLS:** Binance `SOLUSDT` Funding | `sol_ret_30d` | $+0.1327$ | $0.0304$ | $+4.37$ | $< 0.0001$ | $0.1163$ |
| **HAC OLS:** Binance `SOLUSD_PERP` Funding | `jitosol_apy` | $-2.1447$ | $1.5531$ | $-1.38$ | $0.1673$ | $0.0744$ |
| **HAC OLS:** Binance `SOLUSD_PERP` Funding | `save_usdc_apy` | $+0.8099$ | $0.4031$ | $+2.01$ | $0.0445$ | $0.0744$ |
| **HAC OLS:** `COIN-M minus USDT` Spread | `jitosol_apy` | $+0.7714$ | $0.4890$ | $+1.58$ | $0.1147$ | $0.0066$ |

Three results stand out (Figure 1):
1. **Unstaked CIP is overwhelmingly rejected** ($-3.97\%$ p.a. below `Save USDC`, $p = 1.52 \times 10^{-9}$), whereas staking-adjusted parity ($-1.77\%$ p.a.) sits within $+1.67\%$ p.a. of `SOLUSDT` funding—consistent with marginal unstaking and collateral frictions.
2. **One-for-one USD rate pass-through:** `save_usdc_apy` enters with $\beta = +1.0584$ ($p = 0.0070$) on `SOLUSDT`, while `jitosol_apy` enters negatively ($\beta = -2.9161$, $p = 0.0535$).
3. **Null COIN-M vs. USDT spread:** Although `SOLUSD_PERP` averages $+2.08\%$ p.a. above `SOLUSDT`, none of the yield or volatility variables significantly explain daily variations in the `COIN-M minus USDT` spread ($R^2 = 0.0066$).

![Figure 1: Perpetual Carry vs. Unstaked & Staking-Adjusted CIP Benchmarks](../figures/fig1_h1_cip_wedge.png)

### 4.2 H2: Dated Quarterly Futures Provide Direct CIP Pass-Through Without Daily Perp Cointegration

Dated `COIN-M` quarterly futures strip out short-term 8-hour perpetual leverage squeezes, revealing clean CIP economics (Table 3 and Figure 2).

| Contract ($\text{DTE} \ge 7$) | $N$ | Mean Basis | `jitosol_apy` $\beta$ ($p$) | `save_usdc_apy` $\beta$ ($p$) | `sol_ret_30d` $\beta$ ($p$) | $R^2$ | EG Coint $p$ |
|---|---|---|---|---|---|---|---|
| `SOLUSD_261225` (7–182d) | 176 | $+1.13\%$ p.a. | **$-1.8557$** ($0.0213$) | **$+0.8480$** ($0.0001$) | $+0.0302$ ($0.0015$) | $0.2165$ | $0.6979$ |
| `SOLUSD_270326` (96–182d) | 87 | $+1.34\%$ p.a. | $-1.8158$ ($0.0917$) | **$+0.9723$** ($0.0007$) | $+0.0470$ ($0.0002$) | **$0.4122$** | $0.9909$ |

Two clear findings emerge:
1. **Strong CIP pass-through in dated basis:** Over 87 days on `SOLUSD_270326`, CIP yields plus 30-day momentum explain **$41.22\%$** of dated basis variance, with `save_usdc_apy` showing near-exact unit pass-through ($\beta = +0.9723$, $p = 0.0007$). On `SOLUSD_261225` ($N = 176$), `jitosol_apy` enters significantly negatively ($\beta = -1.8557$, HAC SE $= 0.8060$, $p = 0.0213$).
2. **Clean rejection of daily perp cointegration:** Neither quarterly contract cointegrates with daily `SOLUSD_PERP` funding (Engle-Granger $p = 0.6979$ and $0.9909$; correlations $-0.090$ and $-0.011$), showing that dated quarterly futures lock in multi-month CIP carry while daily perpetual funding is dominated by high-frequency funding spikes (`-353%` min).

![Figure 2: Dated Quarterly Futures Basis vs. Staked CIP](../figures/fig2_h2_dated_basis.png)

### 4.3 H3: On-Chain Lending Equilibrium (`JitoSOL` Premium vs. T-Bill Parity)

Across $N = 635$ days (`2025-03-26` to `2026-12-20`, Figure 3):
- **Staking over native SOL lending:** `JitoSOL` exceeds `Kamino SOL` lending by a mean of **$+0.97\%$ p.a.** (std $2.38\%$, $t = 10.27$, $p = 5.64 \times 10^{-23}$), positive on **$82.2\%$ of days** and stationary (ADF $= -6.485$, $p = 1.27 \times 10^{-8}$). That $\approx 1\%$ gap reflects the liquidity convenience yield of instant-withdrawal lending vs. validator epoch unstaking and smart-contract risk.
- **Null DeFi USD spread over US T-bills:** Contrary to H3's expectation of a persistent positive DeFi USD spread, `Save USDC` averages **$-0.05\%$ p.a.** relative to the 3-month US T-bill (`^IRX`, $t = -0.73$, $p = 0.4645$; non-stationary ADF $= -2.118$, $p = 0.2373$), with insignificant sensitivity to 30-day SOL volatility ($\beta = +0.0161$, $p = 0.1021$) and returns ($\beta = -0.0120$, $p = 0.0938$). Over 2025–2026, legacy Solana USDC lending yields converged essentially to US Treasury yields.

![Figure 3: Solana Staking vs. Lending and US 3M T-Bill Equilibrium](../figures/fig3_h3_lending_equilibrium.png)

### 4.4 H4: `BNSOL/SOL` Peg Parity and the October 10, 2025 Liquidation Cascade

Over $N = 663$ days (`2025-02-26` to `2026-12-20`, Figure 4), daily secondary-market excess returns on Binance Spot `BNSOLSOL` over accrued `BNSOL` yield average **$+0.02\text{ bps/day}$** (std $12.47\text{ bps}$, $t = 0.04$, $p = 0.9709$), confirming strict long-run peg efficiency.

However, during tail sell-offs (`SOL` daily return $\le -5\%$, $n = 47$ days), mean excess return drops to **$-5.65\text{ bps/day}$** (vs. $+0.45\text{ bps/day}$ on calm days). Most strikingly, during the **October 10, 2025 market cascade**, `SOL` plunged $-15.91\%$ (`$220.93` $\to$ `$188.43`) and `BNSOL/SOL` de-pegged by **$-228.5\text{ bps}$** (`1.0736` $\to$ `1.0495`)—before rebounding $+140.4\text{ bps}$ on October 11 (`1.0645`), $+67.8\text{ bps}$ on October 12 (`1.0719`), and returning to `1.0736` on October 13 (Table 4). Across the full 663-day sample, HC3 OLS confirms `sol_rv_7d` positively predicts excess return ($\beta = +0.0468$, $p = 0.0030$, capturing post-crash rebound dynamics), whereas linear downside-return slope (`neg_ret_pct`: $\beta = +1.3913$, $p = 0.1493$) and 1-day AR(1) ($\phi = -0.2814$, $p = 0.4704$) are not statistically significant at the 5% level due to the episodic nature of extreme cascades.

| Date (UTC) | `SOL` Close ($) | `SOL` 1d Log Return | `BNSOL/SOL` Price | Excess Peg Return (bps) |
|---|---|---|---|---|
| `2025-10-09` | $\$220.93$ | $-3.60\%$ | `1.0736` | $-0.5\text{ bps}$ |
| `2025-10-10` | $\$188.43$ | **$-15.91\%$** | `1.0495` | **$-228.5\text{ bps}$** |
| `2025-10-11` | $\$177.62$ | $-5.91\%$ | `1.0645` | **$+140.4\text{ bps}$** |
| `2025-10-12` | $\$197.00$ | $+10.36\%$ | `1.0719` | $+67.8\text{ bps}$ |
| `2025-10-13` | $\$208.69$ | $+5.76\%$ | `1.0736` | $+14.4\text{ bps}$ |

![Figure 4: Daily BNSOL/SOL Excess Return and October 10 Cascade](../figures/fig4_h4_bnsol_peg.png)

---

## 5. Limitations and Conclusion

### 5.1 Limitations
1. **Secondary-market vs. protocol redemption NAV:** While `BNSOL/SOL` tracks daily accrued yield with $+0.02\text{ bps/day}$ mean error, Binance Spot does not expose the raw smart-contract redemption exchange rate per block; extreme dislocations such as October 10 (`-228.5 bps`) reflect CEX orderbook liquidity stress rather than protocol slashing.
2. **Perpetual funding clamps and regimes:** Centralised perpetual funding rates have asymmetric interest-rate clamps and discrete 8-hour jumps, limiting daily OLS $R^2$ ($0.1163$) compared with clean multi-month dated quarterly futures ($R^2 = 0.4122$).
3. **Dated futures sample length & bandwidth:** `SOLUSD_270326` covers $87$ days since listing (`2026-09-25`); extending the quarterly basis panel across multiple expiry cycles will sharpen staking-beta precision inside the formal Du, Tepper, & Verdelhan (2018) no-arbitrage bandwidth $[r_{\text{USD}, t} - r_{\text{stake}, t} - \text{unstaking\_friction},\; r_{\text{USD}, t}]$.

### 5.2 Conclusion
Viewing Solana derivatives through the lens of **staking-adjusted Covered Interest Rate Parity** resolves the apparent mystery of negative/compressed CEX SOL perpetual funding. Over 501–663 days, unstaked CIP fails by $-3.97\%$ p.a. ($p = 1.52 \times 10^{-9}$), while `JitoSOL` staking-plus-MEV yields ($5.64\%$–$6.07\%$ p.a.) shift equilibrium carry downward and explain why both perpetuals ($\beta_{\text{USDC}} = +1.058$) and dated quarterly futures (`SOLUSD_270326`: $\beta_{\text{USDC}} = +0.972$, $R^2 = 0.412$; `SOLUSD_261225`: $\beta_{\text{Jito}} = -1.856$, $p = 0.021$) price net staking carry rather than raw USD rates. Meanwhile, on-chain `Save USDC` lending has compressed to parity with 3-month US T-bills (`-0.05%` gap), and `BNSOL/SOL` exhibits tight long-run peg efficiency punctuated by sharp, 72-hour-reverting liquidity discounts (`-228.5 bps` on October 10, 2025).

---

## References

- Du, W., Tepper, A., & Verdelhan, A. (2018). Deviations from Covered Interest Rate Parity. *The Journal of Finance*, 73(3), 915–957.
- John, K., Rivera, T. J., & Saleh, F. (2024). Equilibrium Staking Levels in a Proof-of-Stake Blockchain. Working Paper / AEA Papers.
- Lam, T. L. (2026a). Funding-Rate Dispersion and Basis Dynamics Across Centralised and On-Chain Perpetual Futures: Evidence from Solana. *SSRN Working Paper*. `https://github.com/jlam000/solana-perp-funding-econometrics`
- Lam, T. L. (2026b). Do Prediction Markets Price Digital Options Efficiently? Evidence from Polymarket, Deribit, and CME Fed Funds Futures. *SSRN Working Paper*. `https://github.com/jlam000/polymarket-digital-options`

---

## Appendix: Replication Package

All data, tests, figures, and scripts are publicly archived at `https://github.com/jlam000/solana-staking-cip` and execute deterministically via `python run_all.py` and `pytest`:

1. `scripts/01_discover_yields.py` & `scripts/01b_probe_history.py` — Probes Solana RPC, Jito, Marinade, DeFiLlama Yields, Binance COIN-M dated futures, and Yahoo `^IRX`.
2. `scripts/02_fetch_all_data.py` — Fetches up to 1,665 days of DeFiLlama yields, 501–667 days of Binance/Bybit perp funding, dated quarterly SOL futures, `BNSOLSOL`/`SOLUSDT` spot, and `^IRX`.
3. `scripts/03_build_panel.py` — Constructs the normalised daily panel `data/processed/solana_cip_daily_panel.csv` in `% p.a.` units.
4. `scripts/04_econometrics.py` — Executes pre-registered H1–H4 tests with Newey-West HAC and HC3 standard errors.
5. `scripts/05_make_figures.py` — Generates `figures/fig1_h1_cip_wedge.png` through `figures/fig4_h4_bnsol_peg.png`.
6. `scripts/06_export_paper.py` — Exports `paper/PAPER.docx` and `paper/PAPER.pdf`.
7. `tests/test_cip_invariants.py` — Automated `pytest` suite verifying annualisation, CIP identities, and October 10 cascade records.
