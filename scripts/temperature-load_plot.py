"""清洗（去重、华氏度纠错、尖峰与缺失处理）后做气温-负荷回归，并绘制散点与拟合曲线。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "datasets" / "temperature-load" / "data.csv"
PNG = ROOT / "datasets" / "temperature-load" / "temperature_load.png"
T_HEAT = 16.0
T_COOL = 24.0


def clean(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    n0 = len(out)
    out = out.drop_duplicates()
    print(f"duplicates removed={n0 - len(out)}")

    fahrenheit = out["temp_c"] > 50.0   # 本样本摄氏气温不会超过约 40 °C
    out.loc[fahrenheit, "temp_c"] = (out.loc[fahrenheit, "temp_c"] - 32.0) * 5.0 / 9.0
    print(f"fahrenheit fixed={int(fahrenheit.sum())}")

    # 尖峰：与前后各 12 h 的滚动中位数相差过大
    med = out["load_mw"].rolling(25, center=True, min_periods=6).median()
    spike = (out["load_mw"] - med).abs() > 25.0
    out.loc[spike, "load_mw"] = np.nan
    print(f"load spikes set to missing={int(spike.sum())}")

    miss = out[["temp_c", "load_mw"]].isna().any(axis=1)
    print(f"rows with missing dropped={int(miss.sum())}")
    return out[~miss].reset_index(drop=True)


def r2(y: np.ndarray, yhat: np.ndarray) -> float:
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return 1.0 - ss_res / ss_tot


def fit(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def main() -> None:
    df = pd.read_csv(CSV, parse_dates=["timestamp"])
    c = clean(df)
    print(f"rows kept={len(c)}")

    t = c["temp_c"].to_numpy()
    y = c["load_mw"].to_numpy()
    weekend = (c["day_type"] == "weekend").to_numpy(dtype=float)
    ones = np.ones(len(c))

    b_lin = fit(np.column_stack([ones, t]), y)
    y_lin = b_lin[0] + b_lin[1] * t

    b_quad = fit(np.column_stack([ones, t, t ** 2]), y)
    grid = np.linspace(t.min(), t.max(), 200)
    y_quad = b_quad[0] + b_quad[1] * grid + b_quad[2] * grid ** 2

    hdd = np.maximum(T_HEAT - t, 0.0)
    cdd = np.maximum(t - T_COOL, 0.0)
    b_pw = fit(np.column_stack([ones, hdd, cdd, weekend]), y)
    y_pw = np.column_stack([ones, hdd, cdd, weekend]) @ b_pw

    print(f"linear     load = {b_lin[0]:.2f} + {b_lin[1]:.3f}*T"
          f"    R2={r2(y, y_lin):.3f}")
    print(f"quadratic  load = {b_quad[0]:.2f} + {b_quad[1]:.3f}*T + {b_quad[2]:.4f}*T^2"
          f"    R2={r2(y, b_quad[0] + b_quad[1] * t + b_quad[2] * t ** 2):.3f}")
    print(f"piecewise  load = {b_pw[0]:.2f} + {b_pw[1]:.3f}*HDD{T_HEAT:.0f}"
          f" + {b_pw[2]:.3f}*CDD{T_COOL:.0f} + {b_pw[3]:.2f}*weekend"
          f"    R2={r2(y, y_pw):.3f}")
    print(f"corr(temp, load)={np.corrcoef(t, y)[0, 1]:.3f}")

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    for name, g in c.groupby("day_type"):
        ax[0].scatter(g["temp_c"], g["load_mw"], s=6, alpha=0.35, label=name)
    order = np.argsort(t)
    ax[0].plot(t[order], y_lin[order], color="k", lw=1.2, label="linear")
    ax[0].plot(grid, y_quad, color="tab:red", lw=1.4, label="quadratic")
    ax[0].axvline(T_HEAT, color="gray", ls=":", lw=0.8)
    ax[0].axvline(T_COOL, color="gray", ls=":", lw=0.8)
    ax[0].set_xlabel("temperature (°C)")
    ax[0].set_ylabel("load (MW)")
    ax[0].legend(fontsize=8, markerscale=2)

    daily = c.set_index("timestamp").resample("D")[["temp_c", "load_mw"]].mean()
    ax[1].plot(daily.index, daily["load_mw"], color="tab:blue", lw=0.9, label="daily mean load")
    ax[1].set_ylabel("load (MW)", color="tab:blue")
    ax2 = ax[1].twinx()
    ax2.plot(daily.index, daily["temp_c"], color="tab:orange", lw=0.9, label="daily mean temp")
    ax2.set_ylabel("temperature (°C)", color="tab:orange")
    ax[1].set_xlabel("date")
    fig.suptitle("Temperature vs load (synthetic)")
    fig.tight_layout()
    fig.savefig(PNG, dpi=110)
    print(f"saved {PNG}")


if __name__ == "__main__":
    main()
