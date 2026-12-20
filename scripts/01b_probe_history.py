import requests
import pandas as pd

S = requests.Session()
S.headers.update({"User-Agent": "SolanaStakingCIP/1.0"})

# 1. Find exact Jito pool & biggest Solana USDC/SOL lending pools on DeFiLlama
pools = S.get("https://yields.llama.fi/pools", timeout=20).json()["data"]
for p in sorted([x for x in pools if x.get("chain") == "Solana" and "jito" in (x.get("project") or "").lower()], key=lambda x: x.get("tvlUsd") or 0, reverse=True)[:5]:
    print(f"Jito match: {p['project']:25s} | {p['symbol']:10s} | tvl=${p.get('tvlUsd',0):12,.0f} | apy={p.get('apy')} | pool={p['pool']}")

print("\nTesting DeFiLlama /chart/{pool} lengths:")
test_pools = {
    "BNSOL": "9e709e57-84eb-496b-82ce-2e8f6a17db1b",
    "MSOL": "b3f93865-5ec8-4662-90a0-11808e0aa2bd",
    "Kamino_USDC": "6d681636-0c6d-5ad3-b05f-46117f1f02ae",
    "Kamino_SOL": "525b2dab-ea6a-4cbc-a07f-84ce561d1f83",
}
# Add top jito pool if found
jito_hits = [x for x in pools if x.get("chain") == "Solana" and "jito" in (x.get("project") or "").lower() and "JITOSOL" in (x.get("symbol") or "").upper()]
if jito_hits:
    j_top = sorted(jito_hits, key=lambda x: x.get("tvlUsd") or 0, reverse=True)[0]
    test_pools["JITOSOL"] = j_top["pool"]

for name, pid in test_pools.items():
    r = S.get(f"https://yields.llama.fi/chart/{pid}", timeout=20)
    if r.status_code == 200:
        d = r.json().get("data", [])
        print(f"  {name:12s}: {len(d)} daily points, {d[0]['timestamp'][:10]} to {d[-1]['timestamp'][:10]}")
    else:
        print(f"  {name:12s}: HTTP {r.status_code}")

# 2. Test Binance Dated Futures & COIN-M Funding & BNSOLSOL klines
print("\nTesting Binance COIN-M & BNSOLSOL history:")
for url, params, label in [
    ("https://dapi.binance.com/dapi/v1/klines", {"symbol": "SOLUSD_261225", "interval": "1d", "limit": 500}, "SOLUSD_261225 1d"),
    ("https://dapi.binance.com/dapi/v1/klines", {"symbol": "SOLUSD_270326", "interval": "1d", "limit": 500}, "SOLUSD_270326 1d"),
    ("https://dapi.binance.com/dapi/v1/fundingRate", {"symbol": "SOLUSD_PERP", "limit": 1000}, "SOLUSD_PERP funding"),
    ("https://api.binance.com/api/v3/klines", {"symbol": "BNSOLSOL", "interval": "1d", "limit": 500}, "BNSOLSOL 1d"),
    ("https://api.binance.com/api/v3/klines", {"symbol": "SOLUSDT", "interval": "1d", "limit": 500}, "Spot SOLUSDT 1d"),
]:
    r = S.get(url, params=params, timeout=15)
    if r.status_code == 200 and isinstance(r.json(), list):
        arr = r.json()
        print(f"  {label:20s}: {len(arr)} rows")
    else:
        print(f"  {label:20s}: HTTP {r.status_code} {r.text[:120]}")

# 3. Test Jito stake_pool_stats length
r_j = S.get("https://kobe.mainnet.jito.network/api/v1/stake_pool_stats", timeout=15)
if r_j.status_code == 200:
    js = r_j.json()
    print("\nJito stake_pool_stats keys & lengths:")
    for k, v in js.items():
        if isinstance(v, list):
            print(f"  {k}: {len(v)} items ({v[0]} .. {v[-1]})")
        else:
            print(f"  {k}: {v}")
