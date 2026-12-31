# ee-open-data-samples · 电气教学数据小样

## English quick start

Small synthetic datasets for power engineering. Each [data card](INDEX.md) explains the units, generation method, assumptions and suggested exercises. The linked notebooks contain the sample values and run without a separate file download.

| Dataset | Measurement | Experiment | Output |
| --- | --- | --- | --- |
| [Current](datasets/harmonic-waveform/) | 1,280 samples at 6.4 kHz | [Measure THD](https://colab.research.google.com/github/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/01-harmonics.ipynb) | [Plot](https://github.com/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/01-harmonics.ipynb) |
| [Solar](datasets/pv-daily/) | 96 intervals per weather scenario | [Compare energy](https://colab.research.google.com/github/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/02-solar.ipynb) | [Plot](https://github.com/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/02-solar.ipynb) |
| [Load](datasets/load-daily/) | Three sectors, 15-minute intervals | [Fit a curve](https://colab.research.google.com/github/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/03-load-fit.ipynb) | [Plot](https://github.com/Aimerrhythme/ee-lab-toolkit/blob/main/notebooks/03-load-fit.ipynb) |

To use these CSVs directly, clone [EE Lab Toolkit](https://github.com/Aimerrhythme/ee-lab-toolkit/) alongside this repository. From the toolkit directory, run `python labs/run_labs.py --data ../ee-open-data-samples/datasets`. The [English guide](https://github.com/Aimerrhythme/ee-lab-toolkit/blob/main/README.en.md) also covers MATLAB.

## 中文使用说明

小体量的**合成数据或公开许可数据**样本 + 清洗 / 画图脚本，供课程实验、课程设计起步使用。

## ⚠️ 免责与数据来源声明
- 本仓数据**仅为合成数据**或**明确允许再分发的公开数据**（来源与许可写在每个数据集卡中）。
- **不包含任何学生个人信息（PII）**、不包含企业内部或未经授权数据。
- 合成数据仅用于教学演示，**不代表真实电网 / 电站运行情况**，不可作为工程或科研结论依据。

## 目录

```
datasets/<slug>/
  README.md          # 数据集卡（见下）
  data.csv           # 小样，建议 < 1 MB
scripts/<slug>_*.py  # 生成 / 清洗 / 画图脚本（numpy、pandas、matplotlib）
docs/dataset-convention.md
themes.md / INDEX.md
```

## 数据集卡模板（摘要）
| 字段 | 内容 |
|------|------|
| 名称 / slug | |
| 来源 | 合成（脚本路径 + 随机种子）/ 公开（URL + 许可证） |
| 许可 | MIT / CC-BY-4.0 / … |
| 行数 × 列数、采样间隔 | |
| 列说明 | 列名、含义、单位 |
| 教学用途 | 可做的 2–3 个练习 |
| 已知局限 | |

## 说明

- **中文为主**，必要处附英文术语。
- 本仓由定时自动化**持续追加**内容：每次从 `themes.md` 取一条 `todo` 主题 → 生成条目 → 更新 `INDEX.md` 与 `CHANGELOG.md` → 将主题标为 `done`。
- 定位为**教学材料**，**不代写**毕业设计 / 课程设计 / 论文。
- 许可：MIT（见 `LICENSE`，含教学声明）。
