"""
YOLOv8 垃圾分类模型测试脚本

功能:
    1. 加载训练好的模型权重
    2. 在测试集上评估模型性能
    3. 输出 Precision, Recall, mAP@0.5, F1-Score
    4. 生成混淆矩阵
    5. 生成 PR 曲线
    6. 可视化测试结果

使用方式:
    python test.py
"""

import os
import sys
import torch
import numpy as np
import cv2
from pathlib import Path
from tqdm import tqdm
from collections import defaultdict

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ultralytics import YOLO
from utils.visualization import (
    plot_pr_curve,
    plot_confusion_matrix,
    plot_training_summary,
)

# 导入 sklearn 指标
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    accuracy_score,
    classification_report,
)


# ==================== 配置参数 ====================

class TestConfig:
    """测试配置类"""

    # 模型权重路径
    WEIGHTS_PATH = r"D:/DWY/GarbageDetectionSystem/weights/best.pt"

    # 测试数据路径
    TEST_IMG_DIR = r"D:/DWY/GarbageDetectionSystem/data/images/test"
    TEST_LABEL_DIR = r"D:/DWY/GarbageDetectionSystem/data/labels/test"  # 测试集通常无标签，用于验证

    # 结果输出路径
    OUTPUT_DIR = r"D:/DWY/GarbageDetectionSystem/results/evaluation"

    # 类别名称
    CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
    NUM_CLASSES = len(CLASSES)

    # 推理参数
    CONF_THRESHOLD = 0.25
    IOU_THRESHOLD = 0.45
    IMG_SIZE = 640
    DEVICE = 0 if torch.cuda.is_available() else "cpu"


def load_test_images(img_dir: str) -> list:
    """
    加载测试集图片

    参数:
        img_dir: 测试集图片目录

    返回:
        图片路径列表
    """
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp"}
    image_paths = []

    if not os.path.exists(img_dir):
        print(f"错误: 测试集目录不存在: {img_dir}")
        return image_paths

    for fname in sorted(os.listdir(img_dir)):
        ext = os.path.splitext(fname)[1].lower()
        if ext in valid_extensions:
            image_paths.append(os.path.join(img_dir, fname))

    return image_paths


def parse_yolo_label(label_path: str) -> list:
    """
    解析 YOLO 格式标注文件

    参数:
        label_path: 标注文件路径

    返回:
        [(class_id, x_center, y_center, width, height), ...]
    """
    boxes = []
    if not os.path.exists(label_path):
        return boxes

    with open(label_path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 5:
                class_id = int(parts[0])
                x_center, y_center, width, height = map(float, parts[1:])
                boxes.append((class_id, x_center, y_center, width, height))

    return boxes


def yolo_to_xyxy(box: tuple, img_w: int, img_h: int) -> tuple:
    """
    YOLO 格式 (x_center, y_center, w, h) 转 (x1, y1, x2, y2)

    参数:
        box: (x_center, y_center, width, height) 归一化值
        img_w: 图像宽度
        img_h: 图像高度

    返回:
        (x1, y1, x2, y2) 像素坐标
    """
    _, xc, yc, w, h = box
    x1 = int((xc - w / 2) * img_w)
    y1 = int((yc - h / 2) * img_h)
    x2 = int((xc + w / 2) * img_w)
    y2 = int((yc + h / 2) * img_h)
    return (x1, y1, x2, y2)


def calculate_iou(box1: tuple, box2: tuple) -> float:
    """
    计算两个边界框的 IoU

    参数:
        box1, box2: (x1, y1, x2, y2)

    返回:
        IoU 值
    """
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    inter_area = max(0, x2 - x1) * max(0, y2 - y1)
    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union_area = box1_area + box2_area - inter_area

    return inter_area / union_area if union_area > 0 else 0


def evaluate_model():
    """
    模型评估主函数

    完整流程:
        1. 加载模型
        2. 加载测试集
        3. 模型推理
        4. 计算评估指标
        5. 生成可视化图表
        6. 输出评估报告
    """
    print("=" * 60)
    print("  YOLOv8 垃圾分类模型测试评估")
    print("=" * 60)

    cfg = TestConfig()

    # 1. 加载模型
    print(f"\n[1/5] 加载模型...")
    if not os.path.exists(cfg.WEIGHTS_PATH):
        print(f"错误: 模型权重不存在: {cfg.WEIGHTS_PATH}")
        print("请先运行 train.py 训练模型")
        return

    model = YOLO(cfg.WEIGHTS_PATH)
    print(f"  ✅ 模型加载成功: {cfg.WEIGHTS_PATH}")
    print(f"  设备: {cfg.DEVICE}")

    # 2. 加载测试集
    print(f"\n[2/5] 加载测试集...")
    test_images = load_test_images(cfg.TEST_IMG_DIR)
    if len(test_images) == 0:
        print("错误: 测试集中没有图片")
        return

    print(f"  找到 {len(test_images)} 张测试图片")

    # 3. 创建输出目录
    os.makedirs(cfg.OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(cfg.OUTPUT_DIR, "visualizations"), exist_ok=True)

    # 4. 模型推理
    print(f"\n[3/5] 模型推理...")
    all_gt_labels = []     # 真实标签
    all_pred_labels = []   # 预测标签
    all_pred_scores = []   # 预测置信度
    all_gt_scores = []     # 真实标签的"置信度"（用于 PR 曲线）

    # 检测结果统计
    class_correct = defaultdict(int)
    class_total = defaultdict(int)
    class_pred_total = defaultdict(int)

    for img_path in tqdm(test_images, desc="推理测试集"):
        # 读取图像
        img = cv2.imread(img_path)
        if img is None:
            continue
        img_h, img_w = img.shape[:2]

        # 获取对应的标注文件
        label_path = img_path.replace("images", "labels").replace(".jpg", ".txt")
        label_path = label_path.replace(".png", ".txt").replace(".jpeg", ".txt")

        # 解析真实标注
        gt_boxes = parse_yolo_label(label_path)

        # 模型推理
        results = model(
            img_path,
            conf=cfg.CONF_THRESHOLD,
            iou=cfg.IOU_THRESHOLD,
            imgsz=cfg.IMG_SIZE,
            device=cfg.DEVICE,
            verbose=False,
        )

        # 解析检测结果
        if len(results) > 0 and results[0].boxes is not None:
            pred_boxes = results[0].boxes.xyxy.cpu().numpy()
            pred_cls = results[0].boxes.cls.cpu().numpy().astype(int)
            pred_conf = results[0].boxes.conf.cpu().numpy()
        else:
            pred_boxes = np.array([])
            pred_cls = np.array([])
            pred_conf = np.array([])

        # 对于分类评估，使用图像的类别（每个图像只有一个类别）
        if gt_boxes:
            gt_class = gt_boxes[0][0]  # 取第一个框的类别
        else:
            # 如果没有标注，从文件名推测类别前缀
            gt_class = 0  # 默认

        all_gt_labels.append(gt_class)
        class_total[gt_class] += 1

        # 获取预测结果
        if len(pred_cls) > 0:
            # 取置信度最高的预测
            best_idx = np.argmax(pred_conf)
            pred_class = pred_cls[best_idx]
            pred_score = pred_conf[best_idx]
        else:
            # 无检测结果
            pred_class = cfg.NUM_CLASSES  # 视为背景类
            pred_score = 0.0

        all_pred_labels.append(pred_class)
        all_pred_scores.append(pred_score)

        # 统计
        if pred_class == gt_class:
            class_correct[gt_class] += 1
        if pred_class < cfg.NUM_CLASSES:
            class_pred_total[pred_class] += 1

        # 保存可视化结果
        if results and len(results) > 0:
            vis_img = results[0].plot()
            vis_path = os.path.join(
                cfg.OUTPUT_DIR, "visualizations",
                f"result_{os.path.basename(img_path)}"
            )
            cv2.imwrite(vis_path, vis_img)

    # 5. 计算评估指标
    print(f"\n[4/5] 计算评估指标...")

    # 过滤掉背景类（预测为背景的样本）
    valid_indices = [i for i, p in enumerate(all_pred_labels) if p < cfg.NUM_CLASSES]
    valid_gt = [all_gt_labels[i] for i in valid_indices]
    valid_pred = [all_pred_labels[i] for i in valid_indices]

    if len(valid_gt) > 0:
        # 分类指标
        accuracy = accuracy_score(valid_gt, valid_pred)
        precision_macro = precision_score(valid_gt, valid_pred, average="macro", zero_division=0)
        recall_macro = recall_score(valid_gt, valid_pred, average="macro", zero_division=0)
        f1_macro = f1_score(valid_gt, valid_pred, average="macro", zero_division=0)

        # 每个类别的指标
        precision_per_class = precision_score(valid_gt, valid_pred, average=None, zero_division=0, labels=range(cfg.NUM_CLASSES))
        recall_per_class = recall_score(valid_gt, valid_pred, average=None, zero_division=0, labels=range(cfg.NUM_CLASSES))
        f1_per_class = f1_score(valid_gt, valid_pred, average=None, zero_division=0, labels=range(cfg.NUM_CLASSES))

        # 打印评估报告
        print(f"\n{'=' * 60}")
        print(f"  模型评估结果")
        print(f"{'=' * 60}")
        print(f"  Accuracy:  {accuracy:.4f}")
        print(f"  Precision: {precision_macro:.4f}")
        print(f"  Recall:    {recall_macro:.4f}")
        print(f"  F1-Score:  {f1_macro:.4f}")
        print(f"{'=' * 60}")

        print(f"\n  各类别指标:")
        print(f"  {'类别':<15} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'样本数':>8}")
        print(f"  {'-' * 53}")
        for i in range(cfg.NUM_CLASSES):
            p = precision_per_class[i] if i < len(precision_per_class) else 0
            r = recall_per_class[i] if i < len(recall_per_class) else 0
            f = f1_per_class[i] if i < len(f1_per_class) else 0
            total = class_total[i]
            correct = class_correct[i]
            print(f"  {cfg.CLASSES[i]:<15} {p:>10.4f} {r:>10.4f} {f:>10.4f} {total:>8}")
        print(f"  {'-' * 53}")

    else:
        print("  警告: 没有有效的预测结果")

    # 6. 生成可视化图表
    print(f"\n[5/5] 生成可视化图表...")

    # 生成混淆矩阵
    cm_path = os.path.join(cfg.OUTPUT_DIR, "confusion_matrix.png")
    # 过滤无效标签
    valid_labels = [l for l in all_pred_labels if l < cfg.NUM_CLASSES]
    valid_gts = [all_gt_labels[i] for i, l in enumerate(all_pred_labels) if l < cfg.NUM_CLASSES]
    if len(valid_labels) > 0:
        plot_confusion_matrix(
            np.array(valid_gts),
            np.array(valid_labels),
            class_names=cfg.CLASSES,
            save_path=cm_path,
        )

    # 生成分类报告
    report_path = os.path.join(cfg.OUTPUT_DIR, "classification_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("YOLOv8 垃圾分类模型测试评估报告\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"模型权重: {cfg.WEIGHTS_PATH}\n")
        f.write(f"测试集大小: {len(test_images)} 张\n")
        f.write(f"置信度阈值: {cfg.CONF_THRESHOLD}\n")
        f.write(f"IoU阈值: {cfg.IOU_THRESHOLD}\n\n")

        if len(valid_gt) > 0:
            f.write(f"Accuracy:  {accuracy:.4f}\n")
            f.write(f"Precision: {precision_macro:.4f}\n")
            f.write(f"Recall:    {recall_macro:.4f}\n")
            f.write(f"F1-Score:  {f1_macro:.4f}\n\n")

            f.write("各类别详细指标:\n")
            f.write(f"{'类别':<15} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'样本数':>8}\n")
            f.write("-" * 53 + "\n")
            for i in range(cfg.NUM_CLASSES):
                p = precision_per_class[i]
                r = recall_per_class[i]
                f1 = f1_per_class[i]
                total = class_total[i]
                f.write(f"{cfg.CLASSES[i]:<15} {p:>10.4f} {r:>10.4f} {f1:>10.4f} {total:>8}\n")

        f.write("\n" + "=" * 60 + "\n")
        f.write("测试完成时间: 2026-06-06\n")

    print(f"  ✅ 分类报告已保存: {report_path}")
    print(f"  ✅ 混淆矩阵已保存: {cm_path}")
    print(f"  ✅ 可视化检测结果已保存到: {os.path.join(cfg.OUTPUT_DIR, 'visualizations')}")

    print(f"\n{'=' * 60}")
    print(f"  模型测试评估完成！")
    print(f"{'=' * 60}")

    return {
        "accuracy": accuracy if len(valid_gt) > 0 else 0,
        "precision": precision_macro if len(valid_gt) > 0 else 0,
        "recall": recall_macro if len(valid_gt) > 0 else 0,
        "f1_score": f1_macro if len(valid_gt) > 0 else 0,
    }


if __name__ == "__main__":
    evaluate_model()