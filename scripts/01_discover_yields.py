import json
import requests

S = requests.Session()
S.headers.update({"User-Agent": "SolanaStakingCIP/1.0"})

def check(name, method, url, **kwargs):
    try:
        r = S.request(method, url, timeout=15, **kwargs)
        preview = r.text[:220].replace("\n", " ")
        print(f"[{r.status_code}] {name}: {preview}")
        return r.status_code, (r.json() if r.status_code == 200 else None)
    except Exception as e:
        print(f"[ERR] {name}: {e}")
        return -1, None

print("=== 1. SOLANA RPC ===")
check("RPC getEpochInfo", "POST", "https://api.mainnet-beta.solana.com", json={"jsonrpc":"2.0","id":1,"method":"getEpochInfo"})
check("RPC getInflationRate", "POST", "https://api.mainnet-beta.solana.com", json={"jsonrpc":"2.0","id":1,"method":"getInflationRate"})

print("\n=== 2. JITO & MARINADE APIS ===")
check("Jito stake_pool_stats", "GET", "https://kobe.mainnet.jito.network/api/v1/stake_pool_stats")
check("Jito mev_rewards", "GET", "https://kobe.mainnet.jito.network/api/v1/mev_rewards")
check("Marinade msol apy 1y", "GET", "https://api.marinade.finance/msol/apy/1y")
check("Marinade msol price_sol", "GET", "https://api.marinade.finance/msol/price_sol")

print("\n=== 3. DEFILLAMA FREE YIELDS API ===")
c_dl, dl = check("DeFiLlama pools", "GET", "https://yields.llama.fi/pools")
if c_dl == 200 and isinstance(dl, dict):
    pools = dl.get("data", [])
    print(f"  Total pools: {len(pools)}")
    sol_lst = [p for p in pools if p.get("chain") == "Solana" and any(k in (p.get("symbol") or "").upper() for k in ["JITOSOL", "MSOL", "BSOL", "BNSOL"]) and p.get("project") in ("jito", "marinade-liquid-staking", "blazestake", "binance-staked-sol", "kamino-lend", "drift")]
    for p in sorted(sol_lst, key=lambda x: x.get("tvlUsd") or 0, reverse=True)[:12]:
        print(f"  {p.get('project'):24s} | {p.get('symbol'):12s} | tvl=${p.get('tvlUsd',0):12,.0f} | apy={p.get('apy')} | pool={p.get('pool')}")
    sol_lend = [p for p in pools if p.get("chain") == "Solana" and p.get("symbol") in ("SOL", "USDC", "USDT") and p.get("project") in ("kamino-lend", "drift", "marginfi", "solend")]
    print("  Solana Lending Pools (SOL/USDC/USDT):")
    for p in sorted(sol_lend, key=lambda x: x.get("tvlUsd") or 0, reverse=True)[:10]:
        print(f"  {p.get('project'):24s} | {p.get('symbol'):8s} | tvl=${p.get('tvlUsd',0):12,.0f} | apyBase={p.get('apyBase')} | apyBaseBorrow={p.get('apyBaseBorrow')} | pool={p.get('pool')}")

print("\n=== 4. CEX SOL SPOT / COIN-M / DATED FUTURES ===")
c_ex, ex = check("Binance exchangeInfo (spot)", "GET", "https://api.binance.com/api/v3/exchangeInfo")
if c_ex == 200 and ex:
    syms = [s["symbol"] for s in ex["symbols"] if "SOL" in s["symbol"] and s["status"] == "TRADING" and any(k in s["symbol"] for k in ["BNSOL", "JITOSOL", "MSOL", "SOLUSDT", "SOLUSDC"])]
    print("  Binance Spot SOL/LST pairs:", syms[:15])

c_dm, dm = check("Binance COIN-M exchangeInfo", "GET", "https://dapi.binance.com/dapi/v1/exchangeInfo")
if c_dm == 200 and dm:
    dsyms = [s["symbol"] for s in dm["symbols"] if s["symbol"].startswith("SOL") and s.get("contractStatus") == "TRADING"]
    print("  Binance COIN-M SOL contracts:", dsyms)

c_bb, bb = check("Bybit inverse instruments", "GET", "https://api.bybit.com/v5/market/instruments-info", params={"category": "inverse"})
if c_bb == 200 and bb:
    bsyms = [s["symbol"] for s in bb["result"]["list"] if "SOL" in s["symbol"]]
    print("  Bybit inverse SOL contracts:", bsyms)
