"""生成气温-负荷相关样本（合成），写入 datasets/temperature-load/data.csv。"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "temperature-load" / "data.csv"

SEED = 42
START = "2026-01-01T00:00:00"
HOURS = 365 * 24          # 2026 年不是闰年
T_HEAT = 16.0             # 采暖平衡点（示意）
T_COOL = 24.0             # 制冷平衡点（示意）


def main() -> None:
    rng = np.random.default_rng(SEED)
    ts = pd.date_range(START, periods=HOURS, freq="h")
    doy = ts.day_of_year.to_numpy() - 1
    hour = ts.hour.to_numpy()
    weekend = ts.day_of_week.to_numpy() >= 5

    # 气温：季节项（7 月下旬最高）+ 日变化（15 时最高）+ 慢变天气扰动
    t_season = 15.0 + 13.0 * np.cos(2 * np.pi * (doy - 200) / 365.0)
    t_diurnal = 4.5 * np.cos(2 * np.pi * (hour - 15) / 24.0)
    weather = np.zeros(HOURS)
    eps = rng.normal(0, 0.55, HOURS)
    for i in range(1, HOURS):
        weather[i] = 0.92 * weather[i - 1] + eps[i]
    temp = t_season + t_diurnal + weather

    # 负荷：日内形状（上午与晚峰）× 周末系数 + 采暖 / 制冷响应
    shape = (
        0.72
        + 0.18 * np.exp(-0.5 * ((hour - 10) / 2.4) ** 2)
        + 0.28 * np.exp(-0.5 * ((hour - 19) / 2.2) ** 2)
        + 0.08 * np.exp(-0.5 * ((hour - 15) / 3.0) ** 2)
    )
    base = 42.0 * shape
    base = np.where(weekend, base * 0.86, base)
    cool = 1.55 * np.maximum(temp - T_COOL, 0.0)
    heat = 1.15 * np.maximum(T_HEAT - temp, 0.0)
    load = base + cool + heat + rng.normal(0, 1.1, HOURS)

    df = pd.DataFrame({
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        "temp_c": np.round(temp, 2),
        "load_mw": np.round(load, 2),
        "day_type": np.where(weekend, "weekend", "weekday"),
    })

    # 注入数据质量问题，供清洗练习
    idx = rng.permutation(HOURS)
    df.loc[idx[0:3], "load_mw"] = np.nan          # 3 个负荷缺失
    df.loc[idx[3:5], "temp_c"] = np.nan           # 2 个气温缺失
    for k, add in zip(idx[5:8], [80.0, 75.0, 90.0]):  # 3 个负荷尖峰
        df.loc[k, "load_mw"] = round(float(df.loc[k, "load_mw"]) + add, 2)
    # 1 条气温误记为华氏度：挑夏季午后，换算后明显高于本样本的摄氏气温上限
    summer = np.flatnonzero((doy >= 180) & (doy <= 230) & (hour >= 12) & (hour <= 16)
                            & df["temp_c"].notna().to_numpy() & df["load_mw"].notna().to_numpy())
    summer = np.setdiff1d(summer, idx[:9])
    k_f = int(rng.choice(summer))
    df.loc[k_f, "temp_c"] = round(float(df.loc[k_f, "temp_c"]) * 9 / 5 + 32, 2)
    dup_src = int(idx[9])                          # 1 条完全重复记录
    dup = df.loc[[dup_src]].copy()
    df = pd.concat([df, dup], ignore_index=True)
    df = df.sort_values("timestamp", kind="stable").reset_index(drop=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(df)}")


if __name__ == "__main__":
    main()
