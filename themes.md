# 主题队列 · 数据小样

状态：`todo` 待做 / `doing` 进行中 / `done` 已完成。自动化按顺序取第一条 `todo`。

| # | slug | 主题 | 状态 | 备注 |
|---|------|------|------|------|
| 1 | `load-daily` | 典型日负荷曲线（居民/商业/工业） | done | 合成，15 min |
| 2 | `pv-daily` | 光伏日出力曲线（晴/多云/阴） | done | 合成，含云扰动 |
| 3 | `wind-speed` | 风速序列 + Weibull 拟合 | done | 合成 |
| 4 | `harmonic-waveform` | 含谐波电流波形 | done | 3/5/7 次，可算 THD |
| 5 | `transformer-temp` | 变压器油温与负载 | done | 合成 |
| 6 | `motor-start-current` | 电机启动电流波形 | done | 合成 |
| 7 | `battery-soc` | 储能 SOC 充放电日曲线 | done | 合成 |
| 8 | `ev-charging-load` | 电动汽车充电负荷 | done | 合成 |
| 9 | `voltage-sag-events` | 电压暂降事件样本 | done | 合成 |
| 10 | `temperature-load` | 气温-负荷相关样本 | done | 合成，做回归 |
| 11 | `appliance-power-samples` | 家用电器用电特征样本 | todo | 合成，按有功、无功和功率因数区分设备 |
| 12 | `smart-meter-energy-readings` | 智能电表累计电能读数 | todo | 合成，累计值差分与日用电量统计 |
| 13 | `three-phase-unbalance` | 三相负荷不平衡样本 | todo | 合成，计算三相电压与电流不平衡度 |
| 14 | `bearing-vibration-faults` | 电机轴承振动故障样本 | todo | 合成，正常与内圈、外圈故障的分类 |
| 15 | `battery-cycle-aging` | 锂电池循环老化样本 | todo | 合成，按电池分组划分数据，估计容量衰减 |
| 16 | `microgrid-tou-netload` | 微电网分时电价与净负荷样本 | todo | 合成，合并负荷、光伏与电价数据，计算电费 |
