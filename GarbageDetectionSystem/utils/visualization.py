"""
可视化工具模块

功能:
    1. 绘制训练 Loss 曲线
    2. 绘制 PR 曲线
    3. 绘制混淆矩阵
    4. 绘制检测结果
    5. 生成综合评估报告图表
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")  # 使用非交互式后端，避免 GUI 相关错误
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.metrics import confusion_matrix, precision_recall_curve, average_precision_score

# 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


# ==================== 类别定义 ====================

CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
NUM_CLASSES = len(CLASSES)

# 为每个类别分配颜色（用于可视化）
COLORS = [
    (255, 0, 0),    # 红 - cardboard
    (0, 255, 0),    # 绿 - glass
    (0, 0, 255),    # 蓝 - metal
    (255, 255, 0),  # 黄 - paper
    (255, 0, 255),  # 紫 - plastic
    (0, 255, 255),  # 青 - trash
]


def plot_loss_curve(
    results_csv: str,
    save_path: str = None,
) -> str:
    """
    绘制训练 Loss 曲线

    从 YOLOv8 训练生成的 results.csv 中读取数据，
    绘制 box_loss, cls_loss, dfl_loss 曲线。

    参数:
        results_csv: YOLOv8 训练结果 CSV 文件路径
        save_path: 图片保存路径，默认保存在 results_csv 同级目录

    返回:
        保存的图片路径
    """
    import pandas as pd

    if not os.path.exists(results_csv):
        print(f"错误: 结果文件不存在: {results_csv}")
        return ""

    # 读取 CSV
    data = pd.read_csv(results_csv)

    if save_path is None:
        save_path = os.path.join(os.path.dirname(results_csv), "loss_curve.png")

    plt.figure(figsize=(14, 10))

    # 1. 训练 Loss
    plt.subplot(2, 2, 1)
    if "train/box_loss" in data.columns:
        plt.plot(data["train/box_loss"], label="Box Loss", color="red", linewidth=1.5)
    if "train/cls_loss" in data.columns:
        plt.plot(data["train/cls_loss"], label="Cls Loss", color="blue", linewidth=1.5)
    if "train/dfl_loss" in data.columns:
        plt.plot(data["train/dfl_loss"], label="DFL Loss", color="green", linewidth=1.5)
    plt.title("训练损失曲线 (Training Loss)", fontsize=12)
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 2. 验证 Loss
    plt.subplot(2, 2, 2)
    if "val/box_loss" in data.columns:
        plt.plot(data["val/box_loss"], label="Box Loss", color="red", linewidth=1.5)
    if "val/cls_loss" in data.columns:
        plt.plot(data["val/cls_loss"], label="Cls Loss", color="blue", linewidth=1.5)
    if "val/dfl_loss" in data.columns:
        plt.plot(data["val/dfl_loss"], label="DFL Loss", color="green", linewidth=1.5)
    plt.title("验证损失曲线 (Validation Loss)", fontsize=12)
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 3. 精度指标
    plt.subplot(2, 2, 3)
    if "metrics/precision(B)" in data.columns:
        plt.plot(data["metrics/precision(B)"], label="Precision", color="purple", linewidth=1.5)
    if "metrics/recall(B)" in data.columns:
        plt.plot(data["metrics/recall(B)"], label="Recall", color="orange", linewidth=1.5)
    plt.title("精确率与召回率 (Precision & Recall)", fontsize=12)
    plt.xlabel("Epoch")
    plt.ylabel("Score")
    plt.ylim(0, 1)
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 4. mAP 指标
    plt.subplot(2, 2, 4)
    if "metrics/mAP50(B)" in data.columns:
        plt.plot(data["metrics/mAP50(B)"], label="mAP@0.5", color="green", linewidth=1.5)
    if "metrics/mAP50-95(B)" in data.columns:
        plt.plot(data["metrics/mAP50-95(B)"], label="mAP@0.5:0.95", color="blue", linewidth=1.5)
    plt.title("mAP 曲线 (Mean Average Precision)", fontsize=12)
    plt.xlabel("Epoch")
    plt.ylabel("mAP")
    plt.ylim(0, 1)
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.suptitle("YOLOv8 训练过程可视化", fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Loss 曲线已保存: {save_path}")
    return save_path


def plot_pr_curve(
    y_true: np.ndarray,
    y_score: np.ndarray,
    class_names: list = None,
    save_path: str = None,
) -> str:
    """
    绘制 PR (Precision-Recall) 曲线

    参数:
        y_true: 真实标签 (n_samples, n_classes) one-hot 编码
        y_score: 预测概率 (n_samples, n_classes)
        class_names: 类别名称列表
        save_path: 图片保存路径

    返回:
        保存的图片路径
    """
    if class_names is None:
        class_names = CLASSES

    if save_path is None:
        save_path = "pr_curve.png"

    n_classes = y_true.shape[1]

    plt.figure(figsize=(10, 8))

    # 计算每个类别的 PR 曲线
    all_precision = []
    all_recall = []
    all_ap = []

    for i in range(n_classes):
        precision, recall, _ = precision_recall_curve(y_true[:, i], y_score[:, i])
        ap = average_precision_score(y_true[:, i], y_score[:, i])
        all_precision.append(precision)
        all_recall.append(recall)
        all_ap.append(ap)

        # 绘制该类别的 PR 曲线
        label = f"{class_names[i]} (AP={ap:.3f})"
        plt.plot(recall, precision, linewidth=1.5, label=label)

    # 计算 mean AP
    mean_ap = np.mean(all_ap)
    plt.plot([0, 1], [mean_ap, mean_ap], "k--", linewidth=1, alpha=0.5,
             label=f"mAP@0.5 = {mean_ap:.3f}")

    plt.xlabel("召回率 (Recall)", fontsize=12)
    plt.ylabel("精确率 (Precision)", fontsize=12)
    plt.title("PR 曲线 (Precision-Recall Curve)", fontsize=14, fontweight="bold")
    plt.xlim([0, 1])
    plt.ylim([0, 1.05])
    plt.legend(loc="lower left", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"PR 曲线已保存: {save_path}")
    print(f"mAP@0.5 = {mean_ap:.4f}")
    return save_path


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: list = None,
    save_path: str = None,
    normalize: bool = True,
) -> str:
    """
    绘制混淆矩阵

    参数:
        y_true: 真实标签 (n_samples,)
        y_pred: 预测标签 (n_samples,)
        class_names: 类别名称列表
        save_path: 图片保存路径
        normalize: 是否归一化

    返回:
        保存的图片路径
    """
    if class_names is None:
        class_names = CLASSES

    if save_path is None:
        save_path = "confusion_matrix.png"

    # 计算混淆矩阵
    cm = confusion_matrix(y_true, y_pred, labels=range(len(class_names)))

    if normalize:
        # 归一化
        cm_normalized = cm.astype("float") / (cm.sum(axis=1, keepdims=True) + 1e-10)
        fmt = ".2f"
        annot_data = cm_normalized
    else:
        fmt = "d"
        annot_data = cm

    plt.figure(figsize=(10, 8))
    sns.heatmap(
        annot_data,
        annot=True,
        fmt=fmt,
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        cbar_kws={"label": "比例" if normalize else "数量"},
    )
    plt.xlabel("预测类别 (Predicted)", fontsize=12)
    plt.ylabel("真实类别 (True)", fontsize=12)
    title = "归一化混淆矩阵" if normalize else "混淆矩阵"
    plt.title(f"{title} (Confusion Matrix)", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"混淆矩阵已保存: {save_path}")
    return save_path


def plot_detection_results(
    image: np.ndarray,
    boxes: list,
    scores: list,
    class_ids: list,
    save_path: str = None,
    class_names: list = None,
) -> np.ndarray:
    """
    在图像上绘制检测结果（边界框 + 标签 + 置信度）

    参数:
        image: 输入图像 (RGB, numpy array)
        boxes: 边界框列表 [[x1,y1,x2,y2], ...]
        scores: 置信度列表
        class_ids: 类别 ID 列表
        save_path: 可选的保存路径
        class_names: 类别名称列表

    返回:
        绘制了检测结果的图像
    """
    if class_names is None:
        class_names = CLASSES

    result_img = image.copy()

    for i, (box, score, cls_id) in enumerate(zip(boxes, scores, class_ids)):
        x1, y1, x2, y2 = [int(v) for v in box]
        color = COLORS[cls_id % len(COLORS)]
        class_name = class_names[cls_id] if cls_id < len(class_names) else f"class_{cls_id}"

        # 绘制边界框
        cv2.rectangle(result_img, (x1, y1), (x2, y2), color, 2)

        # 绘制标签背景
        label = f"{class_name}: {score:.2f}"
        (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(result_img, (x1, y1 - label_h - 5), (x1 + label_w + 5, y1), color, -1)

        # 绘制标签文字
        cv2.putText(
            result_img, label, (x1 + 3, y1 - 3),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2,
        )

    if save_path:
        cv2.imwrite(save_path, cv2.cvtColor(result_img, cv2.COLOR_RGB2BGR))
        print(f"检测结果图已保存: {save_path}")

    return result_img


def plot_training_summary(
    results_csv: str,
    output_dir: str = None,
) -> dict:
    """
    生成训练综合报告图表（包含所有关键指标）

    参数:
        results_csv: YOLOv8 训练结果 CSV 文件路径
        output_dir: 输出目录

    返回:
        生成的图片路径字典
    """
    import pandas as pd

    if not os.path.exists(results_csv):
        print(f"错误: 结果文件不存在: {results_csv}")
        return {}

    if output_dir is None:
        output_dir = os.path.dirname(results_csv)

    os.makedirs(output_dir, exist_ok=True)

    data = pd.read_csv(results_csv)

    # 1. Loss 曲线
    loss_path = plot_loss_curve(results_csv, os.path.join(output_dir, "loss_curve.png"))

    # 2. 综合指标图
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))

    metrics_config = [
        ("train/box_loss", "训练 Box Loss", axes[0, 0], "red"),
        ("train/cls_loss", "训练 Cls Loss", axes[0, 1], "blue"),
        ("train/dfl_loss", "训练 DFL Loss", axes[0, 2], "green"),
        ("metrics/precision(B)", "Precision", axes[1, 0], "purple"),
        ("metrics/recall(B)", "Recall", axes[1, 1], "orange"),
        ("metrics/mAP50(B)", "mAP@0.5", axes[1, 2], "darkgreen"),
    ]

    for col_name, title, ax, color in metrics_config:
        if col_name in data.columns:
            ax.plot(data[col_name], color=color, linewidth=1.5)
            ax.set_title(title, fontsize=11)
            ax.set_xlabel("Epoch")
            ax.grid(True, alpha=0.3)

    plt.suptitle("YOLOv8 垃圾分类训练报告", fontsize=16, fontweight="bold")
    plt.tight_layout()
    summary_path = os.path.join(output_dir, "training_summary.png")
    plt.savefig(summary_path, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"训练综合报告已生成: {summary_path}")

    return {
        "loss_curve": loss_path,
        "summary": summary_path,
    }


# 在导入时根据需要导入 cv2
import cv2


if __name__ == "__main__":
    """测试可视化模块"""
    print("可视化模块测试...")

    # 测试 PR 曲线
    np.random.seed(42)
    n_samples = 100
    y_true = np.eye(NUM_CLASSES)[np.random.randint(0, NUM_CLASSES, n_samples)]
    y_score = np.random.rand(n_samples, NUM_CLASSES)
    y_score = y_score / y_score.sum(axis=1, keepdims=True)

    plot_pr_curve(y_true, y_score, save_path="test_pr_curve.png")

    # 测试混淆矩阵
    y_true_labels = np.random.randint(0, NUM_CLASSES, n_samples)
    y_pred_labels = np.random.randint(0, NUM_CLASSES, n_samples)
    plot_confusion_matrix(y_true_labels, y_pred_labels, save_path="test_cm.png")

    print("可视化模块测试完成!")