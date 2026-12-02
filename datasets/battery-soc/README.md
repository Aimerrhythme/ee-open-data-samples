# 储能 SOC 充放电日曲线

## 1. 名称 / slug
- 名称：储能 SOC 充放电日曲线（合成）
- slug：`battery-soc`
- 路径：`datasets/battery-soc/data.csv`

## 2. 来源与生成方式
合成数据，不是实测。脚本：`scripts/battery-soc_generate.py`，随机种子 `42`。

调度指令为三段式：01–05 时谷电充电（约 40 kW）、11–13 时午间消纳充电（约 20 kW）、18–22 时高峰放电（约 45 kW），叠加 5% 随机波动。SOC 由功率积分得到：容量 200 kWh、单向效率 0.95，SOC 限制在 0.10–0.95（到边界时削减功率）。测量 SOC 再加 N(0, 0.003²) 噪声，并人为注入 5 个缺失值和 3 个 ±0.3 的尖峰供清洗练习。

## 3. 许可
MIT（见仓库 LICENSE），含教学声明。

## 4. 规模与采样间隔
288 行 = 3 天 × 96 点，间隔 15 min。

## 5. 列说明
| 列 | 单位 | 说明 |
|----|------|------|
| `timestamp` | 无时区，相对时刻 | ISO 8601；起点 2026-01-01 只是标签 |
| `p_kw` | kW | 储能功率，放电为正、充电为负 |
| `soc_pu` | pu | 测量荷电状态（含噪声、缺失与尖峰） |

## 6. 教学用途
- 缺失插值、尖峰检测（滚动中位数）并比较阈值。
- 对 `p_kw` 积分估算 SOC，与测量值对比，讨论效率与漂移。
- 统计吞吐电量与等效循环次数。

## 7. 已知局限 / 免责
理想化模型：无温度、老化、功率-效率曲线与 SOC 非线性；参数为示意，不是工程依据，也不是代写。

## 8. 快速使用
```python
import pandas as pd
df = pd.read_csv("datasets/battery-soc/data.csv", parse_dates=["timestamp"])
df.plot(x="timestamp", y=["soc_pu", "p_kw"], subplots=True)
```
重新生成：`python scripts/battery-soc_generate.py`；清洗并出图：`python scripts/battery-soc_plot.py`。
