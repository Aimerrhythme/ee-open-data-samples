"""清洗家用电器用电特征样本，并按有功、无功和功率因数区分设备。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "datasets" / "appliance-power-samples" / "data.csv"
PNG = ROOT / "datasets" / "appliance-power-samples" / "appliance_power_samples.png"

ORDER = [
    "electric_kettle",
    "microwave_oven",
    "air_conditioner",
    "washing_machine",
    "refrigerator",
    "led_lamp",
]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    n0 = len(df)
    df = df.drop_duplicates().copy()
    print(f"drop duplicates: {n0} -> {len(df)}")

    pct = df["pf"] > 1.5
    df.loc[pct, "pf"] = df.loc[pct, "pf"] / 100.0
    print(f"pf recorded as percent, divided by 100: {int(pct.sum())}")

    neg_q = df["q_var"] < 0
    df.loc[neg_q, "q_var"] = df.loc[neg_q, "q_var"].abs()
    print(f"negative lagging q flipped to positive: {int(neg_q.sum())}")

    # 各设备功率量级相差很大，尖峰按同一设备的中位数判断
    spike = pd.Series(False, index=df.index)
    for _, g in df.groupby("appliance"):
        med = g["p_w"].median()
        spike.loc[g.index] = g["p_w"] > 1.8 * med
    df.loc[spike, "p_w"] = np.nan
    print(f"p_w spikes set to missing (per-appliance median rule): {int(spike.sum())}")

    miss_before = int(df[["p_w", "pf"]].isna().any(axis=1).sum())
    for col in ["p_w", "q_var", "pf", "current_a"]:
        df[col] = df.groupby("appliance")[col].transform(lambda s: s.fillna(s.median()))
    print(f"rows with missing p_w or pf before fill: {miss_before}")

    # 用清洗后的 P、PF 重算无功，消除尖峰行上残留的旧 Q
    df["q_var"] = df["p_w"] * np.tan(np.arccos(df["pf"].clip(0.05, 0.999)))
    return df


def nearest_centroid(df: pd.DataFrame) -> float:
    feat = df[["p_w", "q_var", "pf"]].to_numpy(dtype=float)
    # 标准化，避免有功的量级压过功率因数
    mu = feat.mean(axis=0)
    sd = feat.std(axis=0)
    sd[sd == 0] = 1.0
    z = (feat - mu) / sd
    labels = df["appliance"].to_numpy()
    cents = {name: z[labels == name].mean(axis=0) for name in ORDER}
    pred = []
    for row in z:
        pred.append(min(ORDER, key=lambda name: float(np.sum((row - cents[name]) ** 2))))
    acc = float(np.mean(np.array(pred) == labels))
    df = df.copy()
    df["pred"] = pred
    print(f"nearest-centroid accuracy (in-sample, standardized P/Q/PF): {acc:.3f}")
    print(pd.crosstab(df["appliance"], df["pred"]).reindex(index=ORDER, columns=ORDER).fillna(0).astype(int))
    return acc


def main() -> None:
    raw = pd.read_csv(CSV)
    print(f"loaded {CSV} rows={len(raw)}")
    df = clean(raw)

    summary = (
        df.groupby("appliance")[["p_w", "q_var", "pf"]]
        .agg(["count", "mean", "std"])
        .reindex(ORDER)
    )
    print(summary.round(3).to_string())
    nearest_centroid(df)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    for name in ORDER:
        g = df[df["appliance"] == name]
        ax[0].scatter(g["p_w"], g["q_var"], s=18, alpha=0.75, label=name)
    ax[0].set_xlabel("active power P (W)")
    ax[0].set_ylabel("reactive power Q (var)")
    ax[0].set_title("P-Q by appliance")
    ax[0].legend(fontsize=7)

    data = [df.loc[df["appliance"] == name, "pf"].to_numpy() for name in ORDER]
    ax[1].boxplot(data, tick_labels=[n.replace("_", "\n") for n in ORDER])
    ax[1].set_ylabel("power factor")
    ax[1].set_title("power factor by appliance")
    ax[1].tick_params(axis="x", labelsize=7)
    fig.suptitle("Household appliance power features (synthetic)")
    fig.tight_layout()
    fig.savefig(PNG, dpi=110)
    print(f"saved {PNG}")


if __name__ == "__main__":
    main()
