from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PANEL_PATH = ROOT / "data" / "processed" / "solana_cip_daily_panel.csv"


def test_panel_lengths_and_cip_identities():
    df = pd.read_csv(PANEL_PATH, index_col=0, parse_dates=True)
    assert len(df) == 1000
    sub_h1 = df[["bn_usdt_fund_ann", "save_usdc_apy", "jitosol_apy", "cip_staked_jito_save"]].dropna()
    assert len(sub_h1) == 501
    assert np.allclose(
        sub_h1["cip_staked_jito_save"],
        sub_h1["save_usdc_apy"] - sub_h1["jitosol_apy"],
        atol=1e-10,
    )


def test_dated_futures_dte_filtering():
    df = pd.read_csv(PANEL_PATH, index_col=0, parse_dates=True)
    d26 = df[df["dec26_dte"] >= 7].dropna(subset=["dec26_basis_ann"])
    m27 = df[df["mar27_dte"] >= 7].dropna(subset=["mar27_basis_ann"])
    assert len(d26) == 176
    assert len(m27) == 87
    assert -30.0 < d26["dec26_basis_ann"].mean() < 30.0
    assert -30.0 < m27["mar27_basis_ann"].mean() < 30.0


def test_oct10_bnsol_cascade_dislocation():
    df = pd.read_csv(PANEL_PATH, index_col=0, parse_dates=True)
    oct10 = df.loc["2025-10-10"]
    oct11 = df.loc["2025-10-11"]
    assert oct10["bnsol_excess_ret_bps"] < -200.0
    assert oct11["bnsol_excess_ret_bps"] > 100.0


def test_extended_multiyear_and_quarterly_panel():
    proc = ROOT / "data" / "processed"
    my = pd.read_csv(proc / "table_multiyear_cip.csv")
    exp = my[my["regime"].str.contains("635")].iloc[0]
    assert int(exp["n_days"]) == 635
    assert float(exp["unstaked_gap_pct"]) < -3.0

    qp = pd.read_csv(proc / "table_quarterly_panel.csv")
    fe = qp[qp["contract"].str.contains("Pooled")].iloc[0]
    assert int(fe["n_days"]) >= 615
    assert float(fe["save_beta"]) > 0.90 and float(fe["jito_beta"]) < -0.90


def test_dtv_band_cascade_and_backtest():
    proc = ROOT / "data" / "processed"
    dtv = pd.read_csv(proc / "table_dtv_band.csv")
    q0 = dtv[(dtv["instrument"].str.contains("Quarterly")) & (dtv["friction_kappa_pct"] == 0.0)].iloc[0]
    p0 = dtv[(dtv["instrument"].str.contains("Perp")) & (dtv["friction_kappa_pct"] == 0.0)].iloc[0]
    assert float(q0["inside_band_pct"]) > 85.0
    assert float(q0["inside_band_pct"]) > float(p0["inside_band_pct"])

    casc = pd.read_csv(proc / "table_1h_cascade.csv")
    assert float(casc.iloc[0]["half_life_hours"]) < 1.2

    bt = pd.read_csv(proc / "table_carry_backtest.csv")
    u = bt[bt["strategy"] == "Unstaked Spot + Short USDT Perp (0% Haircut)"].iloc[0]
    s = bt[bt["strategy"] == "JitoSOL + Short USDT Perp (25% Margin Haircut)"].iloc[0]
    assert float(s["cagr_pct"]) > float(u["cagr_pct"]) + 4.0
    assert float(s["excess_sharpe"]) > 2.5

