# 电动汽车充电负荷

## 1. 名称 / slug
- 名称：电动汽车充电负荷（居民小区无序慢充，合成）
- slug：`ev-charging-load`
- 路径：`datasets/ev-charging-load/data.csv`

## 2. 来源与生成方式
合成数据，不是实测。脚本：`scripts/ev-charging-load_generate.py`，随机种子 `42`。

蒙特卡洛模型：小区 50 辆电动汽车，每车每天以 0.7 的概率回家后插枪；到家时刻 ~ N(18.5 h, 1.5²)（截断在 15:00–23:30），日行驶里程服从对数正态（中位数约 35 km，截断 5–200 km），能耗 0.15 kWh/km，7 kW 交流慢充恒功率充满即停（无序充电）。总负荷 = 在充车辆数 × 7 kW，再叠加 2% 计量波动，并人为注入 5 个缺失值和 3 个 +150 kW 的尖峰供清洗练习。

## 3. 许可
MIT（见仓库 LICENSE），含教学声明。

## 4. 规模与采样间隔
288 行 = 3 天 × 96 点，间隔 15 min。

## 5. 列说明
| 列 | 单位 | 说明 |
|----|------|------|
| `timestamp` | 无时区，相对时刻 | ISO 8601；起点 2026-01-01 只是标签 |
| `n_charging` | 辆 | 该时段在充车辆数（真值，无缺失） |
| `p_kw` | kW | 小区充电总负荷测量值（含波动、缺失与尖峰） |

## 6. 教学用途
- 缺失插值、尖峰检测（滚动中位数）并比较阈值。
- 求日均负荷曲线、峰值时刻与日充电电量，讨论"晚高峰叠加"对配变的影响。
- 改脚本参数（车辆数、充电功率、到家时刻分布）做灵敏度分析；把部分车辆推迟到 23 点后充电，对比有序充电削峰效果。

## 7. 已知局限 / 免责
理想化模型：恒功率充电（无 CC-CV 尾段）、无快充站与工作日/周末差异、车辆间独立；参数为示意，不是工程依据，也不是代写。

## 8. 快速使用
```python
import pandas as pd
df = pd.read_csv("datasets/ev-charging-load/data.csv", parse_dates=["timestamp"])
df.plot(x="timestamp", y=["p_kw", "n_charging"], subplots=True)
```
重新生成：`python scripts/ev-charging-load_generate.py`；清洗并出图：`python scripts/ev-charging-load_plot.py`。
