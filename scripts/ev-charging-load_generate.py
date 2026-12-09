"""生成电动汽车充电负荷（合成，居民小区无序慢充），写入 datasets/ev-charging-load/data.csv。"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "ev-charging-load" / "data.csv"

SEED = 42
DAYS = 3
STEP_MIN = 15
DT_H = STEP_MIN / 60.0
N_EV = 50            # 小区电动汽车数量
P_CHG_KW = 7.0       # 交流慢充桩功率
KWH_PER_KM = 0.15    # 百公里 15 kWh
CHARGE_PROB = 0.7    # 每车每天回家后插枪概率


def main() -> None:
    rng = np.random.default_rng(SEED)
    n = DAYS * 24 * 60 // STEP_MIN
    n_chg = np.zeros(n, dtype=int)
    for day in range(DAYS):
        for _ in range(N_EV):
            if rng.random() > CHARGE_PROB:
                continue
            arrive_h = np.clip(rng.normal(18.5, 1.5), 15.0, 23.5)   # 到家时刻
            km = np.clip(rng.lognormal(np.log(35), 0.5), 5, 200)    # 日行驶里程
            dur_h = km * KWH_PER_KM / P_CHG_KW                       # 充满所需时长
            k0 = int(round((day * 24 + arrive_h) / DT_H))
            k1 = int(round((day * 24 + arrive_h + dur_h) / DT_H))
            k1 = max(k1, k0 + 1)
            n_chg[k0:min(k1, n)] += 1
    p = n_chg * P_CHG_KW * (1 + rng.normal(0, 0.02, n))   # 计量波动
    ts = pd.Timestamp("2026-01-01T00:00:00") + pd.to_timedelta(np.arange(n) * STEP_MIN, unit="min")
    df = pd.DataFrame({
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        "n_charging": n_chg,
        "p_kw": np.round(p, 2),
    })
    # 注入缺失与尖峰，供清洗练习
    miss = rng.choice(n, 5, replace=False)
    df.loc[miss, "p_kw"] = np.nan
    spike = rng.choice(np.setdiff1d(np.arange(n), miss), 3, replace=False)
    df.loc[spike, "p_kw"] = df.loc[spike, "p_kw"] + 150.0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(df)}")


if __name__ == "__main__":
    main()
