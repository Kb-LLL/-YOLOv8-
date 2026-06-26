"""
YOLOv8 垃圾分类训练脚本

功能:
    1. 加载 YOLOv8n 预训练模型
    2. 集成 CBAM 注意力机制改进
    3. 使用自定义数据集进行训练
    4. 保存最佳模型和最后模型
    5. 生成训练过程可视化图表

训练配置:
    - 模型: YOLOv8n + CBAM
    - 数据集: 6 类垃圾分类数据
    - batch_size: 16
    - epochs: 100
    - lr: 0.001
    - optimizer: AdamW
    - 数据增强: Mosaic, MixUp, 随机翻转, 旋转等

使用方式:
    python train.py
"""

import os
import sys
import torch
import yaml
import argparse
from pathlib import Path

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ultralytics import YOLO
from cbam import add_cbam_to_yolo


# ==================== 配置参数 ====================

class TrainingConfig:
    """训练配置类"""

    # 数据集配置
    DATA_YAML = r"D:/DWY/GarbageDetectionSystem/data/data.yaml"

    # 模型配置
    MODEL_NAME = "yolov8n.pt"  # YOLOv8n 预训练模型（自动下载）

    # 训练超参数
    EPOCHS = 100
    BATCH_SIZE = 8   # RTX 4060 Laptop 8GB 使用 8 更安全
    LR = 0.001
    OPTIMIZER = "AdamW"
    WEIGHT_DECAY = 0.0005
    WARMUP_EPOCHS = 3
    WARMUP_MOMENTUM = 0.8

    # 图像尺寸
    IMG_SIZE = 640

    # 数据增强
    MOSAIC = 1.0       # Mosaic 增强概率
    MIXUP = 0.1        # MixUp 增强概率
    FLIPLR = 0.5       # 水平翻转概率
    DEGREES = 10.0     # 旋转角度
    HSV_H = 0.015      # 色调增强
    HSV_S = 0.7        # 饱和度增强
    HSV_V = 0.4        # 明度增强

    # 训练设备
    DEVICE = 0 if torch.cuda.is_available() else "cpu"

    # 输出路径
    PROJECT = r"D:/DWY/GarbageDetectionSystem/results"
    EXPERIMENT_NAME = "garbage_detection_cbam"

    # 早停
    PATIENCE = 20

    # 是否使用 CBAM
    USE_CBAM = False  # 先训练标准 YOLOv8n，CBAM 为实验性功能


def train():
    """
    训练 YOLOv8 垃圾分类模型

    完整流程:
        1. 检查数据集配置
        2. 加载 YOLOv8n 预训练模型
        3. 集成 CBAM 注意力机制
        4. 配置训练超参数
        5. 开始训练
        6. 保存模型
        7. 生成可视化报告
    """
    print("=" * 60)
    print("  YOLOv8 垃圾分类智能检测系统 - 训练模块")
    print("=" * 60)

    cfg = TrainingConfig()

    # 1. 检查数据集
    print(f"\n[1/6] 检查数据集配置...")
    if not os.path.exists(cfg.DATA_YAML):
        print(f"错误: 数据集配置文件不存在: {cfg.DATA_YAML}")
        print("请先运行 utils/dataset_prepare.py 生成数据集")
        return

    with open(cfg.DATA_YAML, "r", encoding="utf-8") as f:
        data_cfg = yaml.safe_load(f)

    nc = data_cfg.get("nc", 6)
    names = data_cfg.get("names", [])
    print(f"  类别数: {nc}")
    print(f"  类别: {names}")
    print(f"  训练设备: {'GPU: ' + torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")

    # 2. 加载模型
    print(f"\n[2/6] 加载 YOLOv8 模型...")

    # 尝试加载预训练模型，如果不存在则下载
    model_path = cfg.MODEL_NAME
    if not os.path.exists(model_path):
        print(f"  预训练模型 {model_path} 不存在，将自动下载...")

    model = YOLO(model_path)
    print(f"  模型加载完成: {model_path}")
    print(f"  模型结构: YOLOv8n")

    # 3. 集成 CBAM 注意力机制
    print(f"\n[3/6] 集成 CBAM 注意力机制...")
    if cfg.USE_CBAM:
        try:
            model = add_cbam_to_yolo(model)
            print("  ✅ CBAM 注意力机制已集成到模型中")
        except Exception as e:
            print(f"  ⚠️ CBAM 集成失败: {e}")
            print("  将继续使用原始 YOLOv8 模型训练")
    else:
        print("  跳过 CBAM 集成（USE_CBAM=False）")

    # 4. 配置训练参数
    print(f"\n[4/6] 配置训练超参数...")
    train_args = {
        "data": cfg.DATA_YAML,
        "epochs": cfg.EPOCHS,
        "batch": cfg.BATCH_SIZE,
        "imgsz": cfg.IMG_SIZE,
        "lr0": cfg.LR,
        "optimizer": cfg.OPTIMIZER,
        "weight_decay": cfg.WEIGHT_DECAY,
        "warmup_epochs": cfg.WARMUP_EPOCHS,
        "warmup_momentum": cfg.WARMUP_MOMENTUM,
        "device": cfg.DEVICE,
        "project": cfg.PROJECT,
        "name": cfg.EXPERIMENT_NAME,
        "patience": cfg.PATIENCE,
        "save": True,
        "save_period": 10,
        "val": True,
        "plots": True,           # 自动生成训练图表
        "verbose": True,
        "exist_ok": True,
        "pretrained": True,
        "cos_lr": True,          # 余弦学习率调度
        "label_smoothing": 0.0,
        "seed": 42,
        # 数据增强参数
        "hsv_h": cfg.HSV_H,
        "hsv_s": cfg.HSV_S,
        "hsv_v": cfg.HSV_V,
        "degrees": cfg.DEGREES,
        "flipud": 0.0,
        "fliplr": cfg.FLIPLR,
        "mosaic": cfg.MOSAIC,
        "mixup": cfg.MIXUP,
        "copy_paste": 0.0,
    }

    print(f"  训练配置:")
    for key, value in train_args.items():
        print(f"    {key}: {value}")

    # 5. 开始训练
    print(f"\n[5/6] 开始训练...")
    print(f"  {'=' * 50}")
    print(f"  模型: YOLOv8n + {'CBAM' if cfg.USE_CBAM else '无CBAM'}")
    print(f"  数据集: {nc} 类垃圾分类")
    print(f"  Epochs: {cfg.EPOCHS} | Batch: {cfg.BATCH_SIZE} | LR: {cfg.LR}")
    print(f"  Optimizer: {cfg.OPTIMIZER}")
    print(f"  设备: {cfg.DEVICE}")
    print(f"  输出目录: {os.path.join(cfg.PROJECT, cfg.EXPERIMENT_NAME)}")
    print(f"  {'=' * 50}")

    try:
        results = model.train(**train_args)
        print(f"\n  ✅ 训练完成!")
    except Exception as e:
        print(f"\n  ❌ 训练过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return

    # 6. 保存模型
    print(f"\n[6/6] 保存模型...")
    output_dir = os.path.join(cfg.PROJECT, cfg.EXPERIMENT_NAME)
    weights_dir = r"D:/DWY/GarbageDetectionSystem/weights"
    os.makedirs(weights_dir, exist_ok=True)

    # 复制最佳模型
    best_model_src = os.path.join(output_dir, "weights", "best.pt")
    last_model_src = os.path.join(output_dir, "weights", "last.pt")

    if os.path.exists(best_model_src):
        best_model_dst = os.path.join(weights_dir, "best.pt")
        # 使用 shutil.copy2 保留文件元数据
        import shutil
        shutil.copy2(best_model_src, best_model_dst)
        print(f"  ✅ 最佳模型已保存: {best_model_dst}")

    if os.path.exists(last_model_src):
        last_model_dst = os.path.join(weights_dir, "last.pt")
        import shutil
        shutil.copy2(last_model_src, last_model_dst)
        print(f"  ✅ 最后模型已保存: {last_model_dst}")

    # 打印最终指标
    print(f"\n{'=' * 60}")
    print(f"  训练完成！训练结果保存在: {output_dir}")
    print(f"  权重文件保存在: {weights_dir}")
    print(f"{'=' * 60}")

    # 输出最佳指标（如果 results 中有）
    if hasattr(results, 'results_dict') and results.results_dict:
        print(f"\n  最佳指标:")
        for metric_name, metric_value in results.results_dict.items():
            print(f"    {metric_name}: {metric_value:.4f}")


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="YOLOv8 垃圾分类训练脚本")
    parser.add_argument("--data", type=str, default=None, help="数据集配置文件路径")
    parser.add_argument("--epochs", type=int, default=None, help="训练轮数")
    parser.add_argument("--batch", type=int, default=None, help="批次大小")
    parser.add_argument("--lr", type=float, default=None, help="学习率")
    parser.add_argument("--optimizer", type=str, default=None, help="优化器")
    parser.add_argument("--no-cbam", action="store_true", help="禁用 CBAM")
    parser.add_argument("--model", type=str, default=None, help="模型名称")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    # 命令行参数覆盖默认配置
    cfg = TrainingConfig()
    if args.data:
        cfg.DATA_YAML = args.data
    if args.epochs:
        cfg.EPOCHS = args.epochs
    if args.batch:
        cfg.BATCH_SIZE = args.batch
    if args.lr:
        cfg.LR = args.lr
    if args.optimizer:
        cfg.OPTIMIZER = args.optimizer
    if args.no_cbam:
        cfg.USE_CBAM = False
    if args.model:
        cfg.MODEL_NAME = args.model

    train()