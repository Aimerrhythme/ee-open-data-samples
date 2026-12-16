"""生成电压暂降事件样本（合成），写入 datasets/voltage-sag-events/data.csv。"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "voltage-sag-events" / "data.csv"

SEED = 42
N_EVENTS = 120
DAYS = 365
F_HZ = 50.0
CYCLE_MS = 1000.0 / F_HZ   # 20 ms

# 起因为示意标签：单相接地、相间短路、三相短路、大电机启动、变压器投运
CAUSES = ["slg_fault", "ll_fault", "3ph_fault", "motor_start", "transformer_energization"]
CAUSE_P = [0.45, 0.22, 0.10, 0.15, 0.08]


def main() -> None:
    rng = np.random.default_rng(SEED)
    # 发生时刻：一年内随机，偏向夏季雷雨季（示意）
    t_day = np.concatenate([rng.uniform(0, DAYS, N_EVENTS // 2),
                            np.clip(rng.normal(200, 45, N_EVENTS - N_EVENTS // 2), 0, DAYS - 1e-3)])
    t_sec = rng.uniform(0, 86400, N_EVENTS)
    order = np.argsort(t_day * 86400 + t_sec)
    t_day, t_sec = t_day[order], t_sec[order]

    cause = rng.choice(CAUSES, N_EVENTS, p=CAUSE_P)
    residual = np.empty(N_EVENTS)
    duration = np.empty(N_EVENTS)
    phases = np.empty(N_EVENTS, dtype=int)
    for i, c in enumerate(cause):
        if c == "slg_fault":
            residual[i] = rng.uniform(0.55, 0.89)
            phases[i] = 1
        elif c == "ll_fault":
            residual[i] = rng.uniform(0.35, 0.85)
            phases[i] = rng.choice([2, 3], p=[0.6, 0.4])
        elif c == "3ph_fault":
            residual[i] = rng.uniform(0.05, 0.70)
            phases[i] = 3
        elif c == "motor_start":
            residual[i] = rng.uniform(0.80, 0.90)
            phases[i] = 3
        else:  # transformer_energization：含谐波，有效值略降
            residual[i] = rng.uniform(0.82, 0.90)
            phases[i] = 3
        if c == "motor_start":
            duration[i] = rng.uniform(500, 5000)
        elif c == "transformer_energization":
            duration[i] = rng.uniform(100, 1000)
        else:  # 故障由保护切除，多数在几个周期到几百毫秒
            duration[i] = np.clip(rng.lognormal(np.log(120), 0.7), 10, 3000)
        if c in ("slg_fault", "ll_fault", "3ph_fault"):
            residual[i] *= 1 + rng.normal(0, 0.01)

    ts = (pd.Timestamp("2026-01-01T00:00:00")
          + pd.to_timedelta(np.floor(t_day), unit="D")
          + pd.to_timedelta(np.floor(t_sec), unit="s"))
    df = pd.DataFrame({
        "event_id": np.arange(1, N_EVENTS + 1),
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        "residual_voltage_pu": np.round(residual, 3),
        "duration_ms": np.round(duration, 1),
        "phases_affected": phases,
        "cause": cause,
    })

    # 注入数据质量问题，供清洗练习
    idx = rng.permutation(N_EVENTS)
    df.loc[idx[0:4], "residual_voltage_pu"] = np.nan                 # 4 个缺失
    df.loc[idx[4], "duration_ms"] = np.nan                            # 1 个缺失
    df.loc[idx[5], "residual_voltage_pu"] = 85.0                      # 单位错误：百分数
    df.loc[idx[6], "residual_voltage_pu"] = -0.4                      # 符号错误
    df.loc[idx[7], "duration_ms"] = round(df.loc[idx[7], "duration_ms"] / 1000.0, 3)  # 误记为秒
    dup = df.loc[[idx[8]]].copy()                                     # 1 条重复记录
    df = pd.concat([df, dup], ignore_index=True)
    df = df.sort_values(["timestamp", "event_id"], kind="stable").reset_index(drop=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(df)}")


if __name__ == "__main__":
    main()
