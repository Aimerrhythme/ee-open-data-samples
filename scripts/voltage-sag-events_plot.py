"""清洗（去重、单位/符号纠错、缺失剔除）并统计电压暂降事件，绘制幅值-持续时间散点图。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "datasets" / "voltage-sag-events" / "data.csv"
PNG = ROOT / "datasets" / "voltage-sag-events" / "voltage_sag_events.png"
CYCLE_MS = 20.0   # 50 Hz


def clean(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    n0 = len(out)
    out = out.drop_duplicates()
    print(f"duplicates removed={n0 - len(out)}")
    r = out["residual_voltage_pu"]
    pct = r > 1.5                       # 百分数误记
    out.loc[pct, "residual_voltage_pu"] = r[pct] / 100.0
    neg = out["residual_voltage_pu"] < 0  # 符号错误
    out.loc[neg, "residual_voltage_pu"] = out.loc[neg, "residual_voltage_pu"].abs()
    print(f"percent-unit fixed={int(pct.sum())} sign fixed={int(neg.sum())}")
    # 持续时间 < 半个周期不合理，视为误记为秒
    sec = out["duration_ms"] < 0.5 * CYCLE_MS
    out.loc[sec, "duration_ms"] = out.loc[sec, "duration_ms"] * 1000.0
    print(f"seconds-unit fixed={int(sec.sum())}")
    miss = out[["residual_voltage_pu", "duration_ms"]].isna().any(axis=1)
    print(f"rows with missing dropped={int(miss.sum())}")
    return out[~miss].reset_index(drop=True)


def classify(d_ms: pd.Series) -> pd.Series:
    # 按 IEEE 1159 持续时间划分（示意）：瞬时 / 暂时 / 临时
    return pd.cut(d_ms, [0.5 * CYCLE_MS, 30 * CYCLE_MS, 3000, 60000],
                  labels=["instantaneous", "momentary", "temporary"], right=True)


def main() -> None:
    df = pd.read_csv(CSV, parse_dates=["timestamp"])
    c = clean(df)
    c["duration_class"] = classify(c["duration_ms"])
    c["is_interruption"] = c["residual_voltage_pu"] < 0.1
    print(f"events kept={len(c)}")
    print(c["duration_class"].value_counts().to_string())
    print("cause counts:\n" + c["cause"].value_counts().to_string())
    print(f"interruption-like (residual<0.1)={int(c.is_interruption.sum())}")
    print(f"median residual={c.residual_voltage_pu.median():.3f} pu, "
          f"median duration={c.duration_ms.median():.0f} ms")

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    for cause, g in c.groupby("cause"):
        ax[0].scatter(g["duration_ms"], g["residual_voltage_pu"], s=18, alpha=0.8, label=cause)
    ax[0].axhline(0.9, color="k", ls="--", lw=0.8)
    ax[0].axhline(0.1, color="k", ls=":", lw=0.8)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("duration (ms, log)")
    ax[0].set_ylabel("residual voltage (pu)")
    ax[0].set_ylim(0, 1)
    ax[0].legend(fontsize=7)
    monthly = c.groupby(c.timestamp.dt.month).size().reindex(range(1, 13), fill_value=0)
    ax[1].bar(monthly.index, monthly.values, color="tab:blue")
    ax[1].set_xlabel("month")
    ax[1].set_ylabel("events")
    ax[1].set_xticks(range(1, 13))
    fig.suptitle("Voltage sag events (synthetic)")
    fig.tight_layout()
    fig.savefig(PNG, dpi=110)
    print(f"saved {PNG}")


if __name__ == "__main__":
    main()
