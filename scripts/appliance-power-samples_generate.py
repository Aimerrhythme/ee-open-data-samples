"""生成家用电器用电特征样本（合成），写入 datasets/appliance-power-samples/data.csv。"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "appliance-power-samples" / "data.csv"

SEED = 42
N_EACH = 40
U_NOM = 220.0

# 示意稳态参数：有功均值/标准差（W）、功率因数均值/标准差。滞后无功记为正。
APPLIANCES = {
    "electric_kettle": dict(p=1800.0, p_sd=55.0, pf=0.995, pf_sd=0.002),
    "microwave_oven": dict(p=1250.0, p_sd=45.0, pf=0.930, pf_sd=0.012),
    "air_conditioner": dict(p=880.0, p_sd=40.0, pf=0.860, pf_sd=0.018),
    "washing_machine": dict(p=420.0, p_sd=32.0, pf=0.710, pf_sd=0.025),
    "refrigerator": dict(p=125.0, p_sd=10.0, pf=0.660, pf_sd=0.025),
    "led_lamp": dict(p=9.5, p_sd=0.7, pf=0.560, pf_sd=0.030),
}


def main() -> None:
    rng = np.random.default_rng(SEED)
    rows = []
    for name, spec in APPLIANCES.items():
        p = rng.normal(spec["p"], spec["p_sd"], N_EACH)
        p = np.clip(p, spec["p"] * 0.75, spec["p"] * 1.25)
        pf = rng.normal(spec["pf"], spec["pf_sd"], N_EACH)
        pf = np.clip(pf, 0.35, 0.999)
        u = np.clip(rng.normal(U_NOM, 2.2, N_EACH), 210.0, 230.0)
        q = p * np.tan(np.arccos(pf))
        s = p / pf
        i = s / u
        for k in range(N_EACH):
            rows.append({
                "appliance": name,
                "voltage_v": round(float(u[k]), 1),
                "current_a": round(float(i[k]), 3),
                "p_w": round(float(p[k]), 2),
                "q_var": round(float(q[k]), 2),
                "pf": round(float(pf[k]), 3),
            })

    df = pd.DataFrame(rows)
    df = df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    df.insert(0, "sample_id", [f"S{i:03d}" for i in range(1, len(df) + 1)])

    # 注入数据质量问题，供清洗练习。避开同一行叠加多种错误。
    idx = rng.permutation(len(df))
    df.loc[idx[0:4], "p_w"] = np.nan          # 4 个有功缺失
    df.loc[idx[4:7], "pf"] = np.nan           # 3 个功率因数缺失
    # 3 个有功尖峰：按该设备自身量级放大，避免和别的设备正常值混淆
    for k, factor in zip(idx[7:10], [2.6, 2.8, 3.1]):
        df.loc[k, "p_w"] = round(float(df.loc[k, "p_w"]) * factor, 2)
    # 2 条功率因数被记成百分数
    for k in idx[10:12]:
        df.loc[k, "pf"] = round(float(df.loc[k, "pf"]) * 100.0, 1)
    # 2 条滞后无功符号写反
    for k in idx[12:14]:
        df.loc[k, "q_var"] = -abs(float(df.loc[k, "q_var"]))
    dup = df.loc[[int(idx[14])]].copy()       # 1 条完全重复记录
    df = pd.concat([df, dup], ignore_index=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(df)}")


if __name__ == "__main__":
    main()
