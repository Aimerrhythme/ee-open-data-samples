"""生成储能 SOC 充放电日曲线（合成），写入 datasets/battery-soc/data.csv。"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "battery-soc" / "data.csv"

SEED = 42
DAYS = 3
STEP_MIN = 15
DT_H = STEP_MIN / 60.0
E_KWH = 200.0        # 额定容量
P_MAX_KW = 50.0      # 额定功率（充放电）
ETA = 0.95           # 单向效率
SOC_MIN, SOC_MAX = 0.10, 0.95


def main() -> None:
    rng = np.random.default_rng(SEED)
    n = DAYS * 24 * 60 // STEP_MIN
    hod = (np.arange(n) * DT_H) % 24
    # 调度指令：夜间谷电充电，傍晚高峰放电，午间小幅光伏消纳充电
    cmd = np.zeros(n)  # kW，放电为正
    cmd[(hod >= 1) & (hod < 5)] = -40.0
    cmd[(hod >= 11) & (hod < 13)] = -20.0
    cmd[(hod >= 18) & (hod < 22)] = 45.0
    cmd = cmd * (1 + rng.normal(0, 0.05, n))
    cmd = np.clip(cmd, -P_MAX_KW, P_MAX_KW)
    soc = np.zeros(n)
    p = np.zeros(n)
    soc[0] = 0.5
    for k in range(n):
        s = soc[k]
        pk = cmd[k]
        # SOC 限幅：到边界时削减功率
        if pk > 0:
            pk = min(pk, (s - SOC_MIN) * E_KWH * ETA / DT_H)
        else:
            pk = max(pk, -(SOC_MAX - s) * E_KWH / (ETA * DT_H))
        p[k] = pk
        if k + 1 < n:
            de = -pk * DT_H / ETA if pk > 0 else -pk * DT_H * ETA
            soc[k + 1] = s + de / E_KWH
    meas = soc + rng.normal(0, 0.003, n)
    ts = pd.Timestamp("2026-01-01T00:00:00") + pd.to_timedelta(np.arange(n) * STEP_MIN, unit="min")
    df = pd.DataFrame({
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        "p_kw": np.round(p, 2),
        "soc_pu": np.round(meas, 4),
    })
    # 注入缺失与尖峰，供清洗练习
    miss = rng.choice(n, 5, replace=False)
    df.loc[miss, "soc_pu"] = np.nan
    spike = rng.choice(np.setdiff1d(np.arange(n), miss), 3, replace=False)
    df.loc[spike, "soc_pu"] = df.loc[spike, "soc_pu"] + rng.choice([-0.3, 0.3], 3)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(df)}")


if __name__ == "__main__":
    main()
