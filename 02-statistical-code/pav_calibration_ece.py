"""
法庭科学似然比（LR）系统校准与性能评估工具包
基于《法庭科学证据评估》（Aitken 等）第 8 章核心公式实现：
1. 池相邻违规者算法（PAV / Isotonic Regression）非参数单调校准
2. 对数似然比成本（Cllr）与最小对数似然比成本（Cllr_min，衡量判别度与校准损失）
3. 经验交叉熵（ECE）三线对比图（参考线 LR=1、原始输出曲线、PAV 完美校准曲线）
4. Tippett 累积分布图（直观展示同源/异源误导性证据率）
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize


def pav_algorithm(scores: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """
    池相邻违规者算法（Pool Adjacent Violators, PAV）
    将原始得分或未校准的 LR 映射为严格单调递增的后验概率 P_star。

    参数:
        scores: 一维数组，系统的原始输出得分或未校准 LR（值越大越支持同源假设 Hp）
        labels: 一维二值数组，真实标签（1 代表同源 Hp 为真，0 代表异源 Hd 为真）
    返回:
        p_star: 与输入 scores 原始顺序对应的单调校准后验概率数组
    """
    order = np.argsort(scores, kind="mergesort")
    sorted_labels = labels[order].astype(float)
    n = len(sorted_labels)

    # 初始化每个样本为一个独立的块（总和, 样本数）
    blocks = [[val, 1] for val in sorted_labels]

    # 迭代合并违反单调性（前块均值 > 后块均值）的相邻块
    i = 0
    while i < len(blocks) - 1:
        mean_curr = blocks[i][0] / blocks[i][1]
        mean_next = blocks[i + 1][0] / blocks[i + 1][1]
        if mean_curr > mean_next:
            blocks[i][0] += blocks[i + 1][0]
            blocks[i][1] += blocks[i + 1][1]
            blocks.pop(i + 1)
            # 合并后需回退检查是否破坏了与前一块的单调性
            if i > 0:
                i -= 1
        else:
            i += 1

    # 展开块均值并还原为输入时的原始样本顺序
    calibrated_sorted = np.concatenate(
        [np.full(count, total / count) for total, count in blocks]
    )
    p_star = np.empty(n, dtype=float)
    p_star[order] = calibrated_sorted
    return p_star


def pav_calibrate_lr(
    lr_same: np.ndarray, lr_diff: np.ndarray, eps: float = 1e-6
) -> tuple[np.ndarray, np.ndarray]:
    """
    使用 PAV 算法计算验证集在理想单调校准下的最优似然比（Optimal Calibrated LR）。
    参考《法庭科学证据评估》式（8.9）与第 8.4.3.2 节。
    """
    n_p = len(lr_same)
    n_d = len(lr_diff)
    scores = np.concatenate([lr_same, lr_diff])
    labels = np.concatenate([np.ones(n_p), np.zeros(n_d)])

    p_star = pav_algorithm(scores, labels)
    # 防止边界概率 0 或 1 导致除零溢出
    p_star = np.clip(p_star, eps, 1.0 - eps)

    # 由校准后验概率反推似然比：LR* = [P* / (1 - P*)] / (N_p / N_d)
    prior_odds = n_p / n_d
    lr_cal = (p_star / (1.0 - p_star)) / prior_odds
    return lr_cal[:n_p], lr_cal[n_p:]


def compute_cllr(lr_same: np.ndarray, lr_diff: np.ndarray) -> float:
    """
    计算对数似然比成本（Log-Likelihood-Ratio Cost, Cllr）。
    Cllr < 1 表示系统有效，越接近 0 性能越好；Cllr = 1 表示无信息量（等价于 LR=1）。
    """
    loss_same = np.mean(np.log2(1.0 + 1.0 / lr_same))
    loss_diff = np.mean(np.log2(1.0 + lr_diff))
    return 0.5 * (loss_same + loss_diff)


def compute_ece_curve(
    lr_same: np.ndarray, lr_diff: np.ndarray, prior_log10_odds: np.ndarray
) -> np.ndarray:
    """
    计算在不同先验对数优势比（log10 Prior Odds）下的经验交叉熵（ECE）。
    参考《法庭科学证据评估》式（8.7）。
    """
    prior_odds = 10.0 ** prior_log10_odds
    p_hp = prior_odds / (1.0 + prior_odds)
    p_hd = 1.0 - p_hp

    ece_values = np.zeros_like(prior_log10_odds, dtype=float)
    for idx, (odds, ph, pd) in enumerate(zip(prior_odds, p_hp, p_hd)):
        term_same = ph * np.mean(np.log2(1.0 + 1.0 / (lr_same * odds)))
        term_diff = pd * np.mean(np.log2(1.0 + lr_diff * odds))
        ece_values[idx] = term_same + term_diff
    return ece_values


def plot_evaluation_report(
    lr_same: np.ndarray,
    lr_diff: np.ndarray,
    save_path: str = "lr_evaluation_report.png",
) -> None:
    """
    生成包含 ECE 曲线与 Tippett 图的综合性能评估报告图。
    """
    # 1. 计算指标与 PAV 校准结果
    cllr_raw = compute_cllr(lr_same, lr_diff)
    lr_same_cal, lr_diff_cal = pav_calibrate_lr(lr_same, lr_diff)
    cllr_min = compute_cllr(lr_same_cal, lr_diff_cal)
    cllr_cal_loss = cllr_raw - cllr_min

    print("=" * 55)
    print("法庭科学似然比（LR）系统统计评估摘要")
    print("=" * 55)
    print(f"同源测试样本数 (Hp): {len(lr_same)} | 异源测试样本数 (Hd): {len(lr_diff)}")
    print(f"总对数似然比成本 (Cllr)     : {cllr_raw:.4f}  (要求 < 1.0)")
    print(f"最小成本/判别力 (Cllr_min)  : {cllr_min:.4f}  (PAV 校准上限)")
    print(f"校准损失 (Cllr_cal)         : {cllr_cal_loss:.4f}  (越小校准越好)")
    print(f"同源假阴性率 (LR < 1 比例)  : {np.mean(lr_same < 1.0) * 100:.2f}%")
    print(f"异源假阳性率 (LR > 1 比例)  : {np.mean(lr_diff > 1.0) * 100:.2f}%")
    print("=" * 55)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150)

    # --- 左图：经验交叉熵（ECE）三线图 ---
    prior_log10_odds = np.linspace(-2.0, 2.0, 200)
    ece_null = compute_ece_curve(np.ones_like(lr_same), np.ones_like(lr_diff), prior_log10_odds)
    ece_raw = compute_ece_curve(lr_same, lr_diff, prior_log10_odds)
    ece_pav = compute_ece_curve(lr_same_cal, lr_diff_cal, prior_log10_odds)

    ax1 = axes[0]
    ax1.plot(prior_log10_odds, ece_null, "k:", linewidth=1.5, label="Null System (LR = 1)")
    ax1.plot(prior_log10_odds, ece_raw, "r-", linewidth=2.0, label=f"Observed System (Cllr={cllr_raw:.3f})")
    ax1.plot(prior_log10_odds, ece_pav, "b--", linewidth=1.8, label=f"PAV Calibrated (Cllr_min={cllr_min:.3f})")
    ax1.set_title("Empirical Cross-Entropy (ECE) Plot", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Prior log10(Odds)", fontsize=10)
    ax1.set_ylabel("Empirical Cross-Entropy (bits)", fontsize=10)
    ax1.set_ylim(bottom=0)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(loc="upper right", fontsize=8.5)

    # --- 右图：Tippett 累积分布图 ---
    log10_same = np.sort(np.log10(lr_same))
    log10_diff = np.sort(np.log10(lr_diff))
    # Y 轴表示 log10(LR) 大于 X 轴特定值的比例 (%)
    y_same = (1.0 - np.arange(1, len(log10_same) + 1) / len(log10_same)) * 100.0
    y_diff = (1.0 - np.arange(1, len(log10_diff) + 1) / len(log10_diff)) * 100.0

    ax2 = axes[1]
    ax2.plot(log10_same, y_same, "b-", linewidth=2.0, label="Same-Source (Hp true)")
    ax2.plot(log10_diff, y_diff, "r--", linewidth=2.0, label="Different-Source (Hd true)")
    ax2.axvline(0.0, color="gray", linestyle="-.", linewidth=1.2, label="Neutral Threshold (log10 LR = 0)")
    ax2.set_title("Tippett Plot (Cumulative Distribution)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("log10(LR) greater than x", fontsize=10)
    ax2.set_ylabel("Proportion of Comparisons (%)", fontsize=10)
    ax2.set_ylim(0, 100)
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(loc="center left", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(save_path)
    print(f"评估图表已保存至: {save_path}")


if __name__ == "__main__":
    # 模拟一组存在轻微过自信（校准偏差）的法庭科学比对系统输出
    rng = np.random.default_rng(seed=2025)
    # 假设同源 log10(LR) 均值 1.8，异源均值 -1.8，但方差偏大导致校准不完美
    sim_log10_lr_same = rng.normal(loc=1.8, scale=1.4, size=500)
    sim_log10_lr_diff = rng.normal(loc=-1.8, scale=1.4, size=500)

    lr_same_sample = 10.0 ** sim_log10_lr_same
    lr_diff_sample = 10.0 ** sim_log10_lr_diff

    plot_evaluation_report(lr_same_sample, lr_diff_sample)
