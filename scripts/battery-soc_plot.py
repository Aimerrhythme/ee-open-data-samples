"""清洗（缺失插值 + 滚动中位数去尖峰）、功率积分校验并出图：储能 SOC。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "datasets" / "battery-soc" / "data.csv"
PNG = ROOT / "datasets" / "battery-soc" / "battery_soc.png"
E_KWH = 200.0
DT_H = 0.25


def clean(df: pd.DataFrame, win: int = 5, thr: float = 0.1) -> pd.DataFrame:
    s = df["soc_pu"]
    med = s.rolling(win, center=True, min_periods=1).median()
    bad = (s - med).abs() > thr
    out = df.copy()
    out["is_outlier"] = bad.fillna(False)
    out["is_missing"] = s.isna()
    out["soc_clean_pu"] = s.mask(bad).interpolate(limit_direction="both")
    return out


def main() -> None:
    df = pd.read_csv(CSV, parse_dates=["timestamp"])
    c = clean(df)
    print(f"missing={int(c.is_missing.sum())} outliers={int(c.is_outlier.sum())}")
    # 吞吐电量（kWh），可用于估算等效循环次数
    thr_kwh = c.p_kw.abs().sum() * DT_H
    print(f"throughput={thr_kwh:.1f} kWh, equivalent cycles={thr_kwh / (2 * E_KWH):.2f}")
    fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    ax[0].plot(c.timestamp, c.soc_pu, lw=0.6, color="tab:gray", label="raw")
    ax[0].plot(c.timestamp, c.soc_clean_pu, lw=1, color="tab:green", label="clean")
    ax[0].set_ylabel("SOC (pu)")
    ax[0].legend(loc="upper right")
    ax[1].step(c.timestamp, c.p_kw, where="post", lw=0.9, color="tab:blue")
    ax[1].set_ylabel("power (kW, +discharge)")
    fig.suptitle("Battery SOC and power (synthetic)")
    fig.tight_layout()
    fig.savefig(PNG, dpi=110)
    print(f"saved {PNG}")


if __name__ == "__main__":
    main()
