"""清洗（缺失插值 + 滚动中位数去尖峰）、日均曲线与峰值统计并出图：电动汽车充电负荷。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "datasets" / "ev-charging-load" / "data.csv"
PNG = ROOT / "datasets" / "ev-charging-load" / "ev_charging_load.png"
DT_H = 0.25


def clean(df: pd.DataFrame, win: int = 5, thr: float = 60.0) -> pd.DataFrame:
    s = df["p_kw"]
    med = s.rolling(win, center=True, min_periods=1).median()
    bad = (s - med).abs() > thr
    out = df.copy()
    out["is_outlier"] = bad.fillna(False)
    out["is_missing"] = s.isna()
    out["p_clean_kw"] = s.mask(bad).interpolate(limit_direction="both")
    return out


def main() -> None:
    df = pd.read_csv(CSV, parse_dates=["timestamp"])
    c = clean(df)
    print(f"missing={int(c.is_missing.sum())} outliers={int(c.is_outlier.sum())}")
    days = c.timestamp.dt.normalize().nunique()
    e_day = c.p_clean_kw.sum() * DT_H / days
    peak = c.loc[c.p_clean_kw.idxmax()]
    print(f"daily energy={e_day:.0f} kWh, peak={peak.p_clean_kw:.0f} kW at {peak.timestamp:%H:%M}")
    prof = c.groupby(c.timestamp.dt.hour + c.timestamp.dt.minute / 60).p_clean_kw.mean()
    fig, ax = plt.subplots(2, 1, figsize=(10, 6))
    ax[0].plot(c.timestamp, c.p_kw, lw=0.6, color="tab:gray", label="raw")
    ax[0].plot(c.timestamp, c.p_clean_kw, lw=1, color="tab:orange", label="clean")
    ax[0].set_ylabel("load (kW)")
    ax[0].legend(loc="upper left")
    ax[1].plot(prof.index, prof.values, color="tab:orange")
    ax[1].set_xlabel("hour of day")
    ax[1].set_ylabel("mean load (kW)")
    ax[1].set_xlim(0, 24)
    fig.suptitle("EV charging load, residential uncontrolled (synthetic)")
    fig.tight_layout()
    fig.savefig(PNG, dpi=110)
    print(f"saved {PNG}")


if __name__ == "__main__":
    main()
