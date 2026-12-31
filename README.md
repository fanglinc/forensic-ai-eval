# Forensic AI Eval & Bayesian Evidence Lab

> **法庭科学统计学、似然比（LR）校准与深度伪造/AI 评估研究档案库**

本仓库用于系统梳理法庭科学证据评估中的核心统计学方法、AI 系统的适用边界评估框架，以及国内外伪造人像与深度伪造检验标准。内容分为**研究构想（Ideas）**、**统计评估代码（Code）**与**标准/文献精炼总结（Lessons & Guides）**三大模块。

---

## 目录导航与核心内容

```text
forensic-ai-eval/
├── README.md
├── 01-ideas-and-proposals/       # 【想法】研究设想、方法论演进与待验证命题
│   └── hmi-ai-eval-framework.md
├── 02-statistical-code/          # 【代码】似然比(LR)校准、Cllr/ECE计算与可视化
│   └── pav_calibration_ece.py
└── 03-lessons-and-guides/        # 【经验总结】国标解读、国际指南与统计避坑清单
    ├── gb-45429-45430-checklist.md
    ├── gb-45431-system-eval.md
    └── lr-framework-and-calibration-notes.md
    └── enfsi-evaluative-reporting-checklist.md
```

### 1. 研究构想与方法论探索 (`01-ideas-and-proposals/`)
* **[AI 适用边界与“客观算法 + 主观人机交互（HMI）”双轨评估框架构想](./01-ideas-and-proposals/hmi-ai-eval-framework.md)**
  * 结合 NIST OpenMFC 挑战赛经验，探讨实验室指标与真实业务场景的鸿沟，提出融合客观系统指标与专家人机交互（HMI）效能的双轨评估路径及模型适用边界说明书（Model Card）设想。

### 2. 统计学评估与校准代码 (`02-statistical-code/`)
* **[似然比（LR）单调校准与综合性能评估脚本 (`pav_calibration_ece.py`)](./02-statistical-code/pav_calibration_ece.py)**
  * 实现池相邻违规者算法（**PAV** / Isotonic Regression）非参数校准。
  * 计算总对数似然比成本（$C_{llr}$）、最小判别成本（$C_{llr}^{\min}$）及校准损失（$C_{llr}^{\text{cal}}$）。
  * 自动绘制**经验交叉熵（ECE）三线对比图**与 **Tippett 累积分布图**。

### 3. 标准拆解与理论精炼总结 (`03-lessons-and-guides/`)
* **[法庭科学伪造人像检验标准核心清单（GB/T 45429 & 45430—2025）](./03-lessons-and-guides/gb-45429-45430-checklist.md)**
  * 提炼伪造人像四大分类（篡改、深度伪造、对抗攻击、呈现攻击）、五级鉴定意见体系，以及设备辅助客观特征、静态单帧审查与动态连续帧审查清单。
* **[伪造人像检验系统评测标准笔记（GB/T 45431—2025）](./03-lessons-and-guides/gb-45431-system-eval.md)**
  * 整理评测数据集构建规范（真假 1:1 配比、5 类典型干扰、信噪比 $\ge 20\text{dB}$）、系统五大功能要求及准确度/鲁棒性/耗时计算公式。
* **[似然比（LR）评估框架与统计校准核心笔记](./03-lessons-and-guides/lr-framework-and-calibration-notes.md)**
  * 梳理贝叶斯评估范式与主张层级，总结转置条件谬误等常见统计误区，以及系统校准的验证逻辑。
* **[ENFSI 法庭科学评估报告实操自查表（Audit & Practice Checklist）](./03-lessons-and-guides/enfsi-evaluative-reporting-checklist.md)**
  * 整合 ENFSI 评估报告指南（v3.0）四大核心原则（平衡性、逻辑性、稳健性、透明性）、预评估卷宗留痕要求、条件信息披露及定性支持度量表速查。
---

## 快速运行评估代码

本地运行统计评估与图表生成脚本仅需基础科学计算依赖：

```bash
pip install numpy scipy matplotlib
python 02-statistical-code/pav_calibration_ece.py
```

运行后将在控制台输出 $C_{llr}$、$C_{llr}^{\min}$ 及假阳/假阴性率摘要，并在当前目录生成双联评估报告图 `lr_evaluation_report.png`。

---

## 主要参考标准与文献来源

1. **国家标准**：
   * `GB/T 45429—2025`《法庭科学 伪造人像 检验通则》
   * `GB/T 45430—2025`《法庭科学 伪造人像 深度伪造检验》
   * `GB/T 45431—2025`《法庭科学 伪造人像 检验系统评测》
2. **国际指南与报告**：
   * *ENFSI Guideline for Evaluative Reporting in Forensic Science* (Approved version 3.0)
   * NIST *Open Media Forensics Challenge (OpenMFC)* Evaluation Report
3. **学术专著与论文**：
   * Colin Aitken 等，《法庭科学证据评估》（第 8 章：证据评估方法的性能评估）
   * Geoffrey Stewart Morrison 等，*Nothing new under the sun: The NIST primer on “Probability and Likelihood Ratios” gives a misleading negative portrayal of the likelihood-ratio framework* (2025)
