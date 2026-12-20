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
