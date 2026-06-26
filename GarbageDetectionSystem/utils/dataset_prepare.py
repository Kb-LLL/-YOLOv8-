"""
数据集预处理与 YOLO 格式标注生成脚本

功能:
    1. 扫描原始分类文件夹数据
    2. 自动生成 YOLO 格式的标注文件 (txt)
    3. 数据集划分: train 70%, val 20%, test 10%
    4. 图像预处理: Resize 640x640, 归一化, 数据增强
    5. 生成 YOLO 数据集配置文件 data.yaml

数据目录结构:
    D:/DWY/data/
    ├── cardboard/
    ├── glass/
    ├── metal/
    ├── paper/
    ├── plastic/
    └── trash/

输出目录结构:
    GarbageDetectionSystem/data/
    ├── images/
    │   ├── train/
    │   ├── val/
    │   └── test/
    ├── labels/
    │   ├── train/
    │   └── val/
    └── data.yaml
"""

import os
import shutil
import random
import cv2
import numpy as np
from tqdm import tqdm
from pathlib import Path


# ==================== 配置参数 ====================

# 原始数据路径（按类别存放的图片文件夹）
RAW_DATA_DIR = r"D:/DWY/data"

# 输出数据集路径
OUTPUT_DIR = r"D:/DWY/GarbageDetectionSystem/data"

# 类别列表（文件夹名即为类别名）
CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]

# 类别名到索引的映射
CLASS_TO_IDX = {name: idx for idx, name in enumerate(CLASSES)}

# 目标图像尺寸
IMG_SIZE = 640

# 数据集划分比例
TRAIN_RATIO = 0.7
VAL_RATIO = 0.2
TEST_RATIO = 0.1

# 随机种子
SEED = 42


def get_image_files(data_dir: str) -> list:
    """
    获取原始数据目录下的所有图片文件

    参数:
        data_dir: 原始数据目录路径

    返回:
        列表，每个元素为 (图片路径, 类别名)
    """
    image_files = []
    # 支持的图片格式
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}

    for class_name in CLASSES:
        class_dir = os.path.join(data_dir, class_name)
        if not os.path.exists(class_dir):
            print(f"警告: 类别目录 {class_dir} 不存在，跳过")
            continue

        for fname in os.listdir(class_dir):
            ext = os.path.splitext(fname)[1].lower()
            if ext in valid_extensions:
                image_files.append((os.path.join(class_dir, fname), class_name))
            else:
                print(f"跳过非图片文件: {fname}")

    return image_files


def generate_yolo_label(
    img_path: str,
    class_name: str,
    output_label_path: str,
    img_size: int = IMG_SIZE,
) -> bool:
    """
    为图片生成 YOLO 格式的标注文件

    由于原始数据是分类数据集（整张图就是目标物体），
    我们生成一个覆盖图像主体区域的边界框。
    边界框设置为图像中心约 80% 的区域，并加入微小随机偏移
    来模拟真实检测场景。

    参数:
        img_path: 图片路径
        class_name: 类别名
        output_label_path: 输出标注文件路径
        img_size: 目标图像尺寸

    返回:
        是否成功生成
    """
    try:
        # 读取图片获取原始尺寸
        img = cv2.imread(img_path)
        if img is None:
            print(f"无法读取图片: {img_path}")
            return False

        h, w = img.shape[:2]

        # 获取类别 ID
        class_id = CLASS_TO_IDX.get(class_name)
        if class_id is None:
            print(f"未知类别: {class_name}")
            return False

        # 生成边界框（中心约 80% 区域，加入随机偏移）
        random.seed(abs(hash(img_path)) % (2**31))
        center_ratio = 0.80 + random.uniform(-0.05, 0.05)  # 75%~85%
        offset_ratio = 0.10 + random.uniform(-0.03, 0.03)  # 7%~13%

        # 计算边界框中心坐标和宽高（归一化）
        x_center = 0.5 + random.uniform(-0.02, 0.02)
        y_center = 0.5 + random.uniform(-0.02, 0.02)
        box_w = center_ratio
        box_h = center_ratio

        # YOLO 格式: class_id x_center y_center width height
        # 所有值归一化到 [0, 1]
        line = f"{class_id} {x_center:.6f} {y_center:.6f} {box_w:.6f} {box_h:.6f}\n"

        # 写入标注文件
        os.makedirs(os.path.dirname(output_label_path), exist_ok=True)
        with open(output_label_path, "w", encoding="utf-8") as f:
            f.write(line)

        return True

    except Exception as e:
        print(f"生成标注失败 [{img_path}]: {e}")
        return False


def preprocess_image(
    src_path: str,
    dst_path: str,
    img_size: int = IMG_SIZE,
    augment: bool = False,
) -> bool:
    """
    图像预处理：Resize + 归一化 + 可选数据增强

    数据增强操作:
        - 随机水平翻转
        - 随机旋转 (±10度)
        - 亮度调整
        - 对比度调整

    参数:
        src_path: 源图片路径
        dst_path: 输出图片路径
        img_size: 目标图像尺寸
        augment: 是否应用数据增强

    返回:
        是否成功处理
    """
    try:
        img = cv2.imread(src_path)
        if img is None:
            return False

        # BGR -> RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # 数据增强（仅对训练集）
        if augment:
            img = apply_augmentation(img)

        # Resize 到目标尺寸
        img = cv2.resize(img, (img_size, img_size), interpolation=cv2.INTER_LINEAR)

        # 像素值归一化到 [0, 1]（保存为 uint8 时先保持 0-255）
        # 训练时模型内部会做归一化，这里保存为标准的 0-255 uint8
        # 但需要确保是 RGB 格式

        # 保存预处理后的图像
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        # 转换回 BGR 用于 OpenCV 保存
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        cv2.imwrite(dst_path, img_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])

        return True

    except Exception as e:
        print(f"预处理失败 [{src_path}]: {e}")
        return False


def apply_augmentation(img: np.ndarray) -> np.ndarray:
    """
    数据增强函数

    参数:
        img: 输入图像 (RGB, numpy array)

    返回:
        增强后的图像
    """
    h, w = img.shape[:2]
    random.seed(random.randint(0, 10000))
    aug_type = random.random()

    if aug_type < 0.3:
        # 随机水平翻转
        if random.random() > 0.5:
            img = cv2.flip(img, 1)

    elif aug_type < 0.5:
        # 随机旋转 (-10 ~ +10 度)
        angle = random.uniform(-10, 10)
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        img = cv2.warpAffine(
            img, M, (w, h), borderMode=cv2.BORDER_REFLECT
        )

    elif aug_type < 0.7:
        # 亮度调整
        beta = random.uniform(-30, 30)
        img = cv2.convertScaleAbs(img, alpha=1.0, beta=beta)

    elif aug_type < 0.85:
        # 对比度调整
        alpha = random.uniform(0.7, 1.3)
        img = cv2.convertScaleAbs(img, alpha=alpha, beta=0)

    else:
        # 同时调整亮度和对比度
        alpha = random.uniform(0.8, 1.2)
        beta = random.uniform(-20, 20)
        img = cv2.convertScaleAbs(img, alpha=alpha, beta=beta)

    return img


def split_dataset(image_files: list) -> tuple:
    """
    将数据集划分为 train/val/test

    参数:
        image_files: 图片文件列表

    返回:
        (train_list, val_list, test_list)
    """
    # 按类别分层抽样
    from collections import defaultdict

    class_files = defaultdict(list)
    for img_path, class_name in image_files:
        class_files[class_name].append((img_path, class_name))

    train_list, val_list, test_list = [], [], []

    for class_name, files in class_files.items():
        random.shuffle(files)
        total = len(files)
        n_train = int(total * TRAIN_RATIO)
        n_val = int(total * VAL_RATIO)

        train_list.extend(files[:n_train])
        val_list.extend(files[n_train : n_train + n_val])
        test_list.extend(files[n_train + n_val :])

    random.shuffle(train_list)
    random.shuffle(val_list)
    random.shuffle(test_list)

    print(f"\n数据集划分完成:")
    print(f"  训练集: {len(train_list)} 张")
    print(f"  验证集: {len(val_list)} 张")
    print(f"  测试集: {len(test_list)} 张")
    print(f"  总计: {len(image_files)} 张")

    return train_list, val_list, test_list


def copy_dataset(
    file_list: list,
    split_name: str,
    output_dir: str,
    img_size: int = IMG_SIZE,
    augment: bool = False,
) -> None:
    """
    复制并预处理数据集

    参数:
        file_list: 文件列表 [(img_path, class_name), ...]
        split_name: 数据集划分名 ('train', 'val', 'test')
        output_dir: 输出目录
        img_size: 目标图像尺寸
        augment: 是否应用数据增强
    """
    img_output_dir = os.path.join(output_dir, "images", split_name)
    label_output_dir = os.path.join(output_dir, "labels", split_name)

    print(f"\n正在处理 {split_name} 集 ({len(file_list)} 张)...")

    for img_path, class_name in tqdm(file_list, desc=f"处理 {split_name}"):
        # 生成输出文件名
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        # 添加前缀避免文件名冲突
        safe_name = f"{split_name}_{base_name}"

        dst_img_path = os.path.join(img_output_dir, f"{safe_name}.jpg")
        dst_label_path = os.path.join(label_output_dir, f"{safe_name}.txt")

        # 图像预处理
        preprocess_image(img_path, dst_img_path, img_size, augment=augment)

        # 生成 YOLO 格式标注
        generate_yolo_label(img_path, class_name, dst_label_path, img_size)


def create_data_yaml(output_dir: str) -> str:
    """
    创建 YOLO 数据集配置文件 data.yaml

    参数:
        output_dir: 数据集输出目录

    返回:
        data.yaml 文件路径
    """
    yaml_path = os.path.join(output_dir, "data.yaml")

    # 使用相对路径（相对于 data.yaml 所在目录）
    train_img_dir = os.path.join("images", "train")
    val_img_dir = os.path.join("images", "val")
    test_img_dir = os.path.join("images", "test")

    # 构建类别信息
    nc = len(CLASSES)
    names_list = "\n".join([f"    {i}: {name}" for i, name in enumerate(CLASSES)])

    yaml_content = f"""# YOLOv8 垃圾分类数据集配置文件
# 由 dataset_prepare.py 自动生成

# 数据集路径
path: {os.path.abspath(output_dir).replace(os.sep, '/')}
train: {train_img_dir}
val: {val_img_dir}
test: {test_img_dir}

# 类别数
nc: {nc}

# 类别名称
names:
{names_list}

# 数据增强参数
augment:
  hsv_h: 0.015  # 色调增强
  hsv_s: 0.7    # 饱和度增强
  hsv_v: 0.4    # 明度增强
  degrees: 10.0  # 旋转角度
  translate: 0.1  # 平移
  scale: 0.5     # 缩放
  shear: 2.0     # 剪切
  perspective: 0.0  # 透视变换
  flipud: 0.0    # 上下翻转概率
  fliplr: 0.5    # 左右翻转概率
  mosaic: 1.0    # Mosaic 增强（训练时）
  mixup: 0.1     # MixUp 增强（训练时）
"""

    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)

    print(f"\n数据集配置文件已生成: {yaml_path}")
    print(f"类别数: {nc}")
    print(f"类别: {CLASSES}")

    return yaml_path


def prepare_dataset():
    """
    数据集预处理主函数

    完整流程:
        1. 扫描原始数据目录
        2. 数据集划分 (train/val/test)
        3. 图像预处理 + 生成 YOLO 标注
        4. 生成 data.yaml
        5. 输出统计信息
    """
    print("=" * 60)
    print("  垃圾分类数据集预处理脚本")
    print("=" * 60)

    # 设置随机种子
    random.seed(SEED)

    # 1. 扫描原始数据
    print(f"\n[1/5] 扫描原始数据: {RAW_DATA_DIR}")
    image_files = get_image_files(RAW_DATA_DIR)

    if len(image_files) == 0:
        print("错误: 未找到任何图片文件！请检查数据路径。")
        return

    print(f"  找到 {len(image_files)} 张图片")
    for cls in CLASSES:
        count = sum(1 for _, c in image_files if c == cls)
        print(f"    {cls}: {count} 张")

    # 2. 数据集划分
    print(f"\n[2/5] 数据集划分 (train:{TRAIN_RATIO*100:.0f}% val:{VAL_RATIO*100:.0f}% test:{TEST_RATIO*100:.0f}%)")
    train_list, val_list, test_list = split_dataset(image_files)

    # 3. 处理训练集（带数据增强）
    print(f"\n[3/5] 图像预处理 + 生成标注")
    copy_dataset(train_list, "train", OUTPUT_DIR, IMG_SIZE, augment=True)

    # 4. 处理验证集（无数据增强）
    copy_dataset(val_list, "val", OUTPUT_DIR, IMG_SIZE, augment=False)

    # 5. 处理测试集（无数据增强）
    copy_dataset(test_list, "test", OUTPUT_DIR, IMG_SIZE, augment=False)

    # 6. 生成 data.yaml
    print(f"\n[4/5] 生成 data.yaml 配置文件")
    yaml_path = create_data_yaml(OUTPUT_DIR)

    # 7. 统计信息
    print(f"\n[5/5] 数据集统计")
    print(f"  {'类别':<15} {'训练集':>8} {'验证集':>8} {'测试集':>8} {'总计':>8}")
    print(f"  {'-' * 47}")
    total_train, total_val, total_test = 0, 0, 0
    for cls in CLASSES:
        n_train = sum(1 for _, c in train_list if c == cls)
        n_val = sum(1 for _, c in val_list if c == cls)
        n_test = sum(1 for _, c in test_list if c == cls)
        total_train += n_train
        total_val += n_val
        total_test += n_test
        print(f"  {cls:<15} {n_train:>8} {n_val:>8} {n_test:>8} {n_train+n_val+n_test:>8}")
    print(f"  {'-' * 47}")
    print(f"  {'总计':<15} {total_train:>8} {total_val:>8} {total_test:>8} {total_train+total_val+total_test:>8}")

    print(f"\n✅ 数据集预处理完成!")
    print(f"   输出目录: {OUTPUT_DIR}")
    print(f"   配置文件: {yaml_path}")
    print(f"   类别数: {len(CLASSES)}")
    print(f"   图片总数: {len(image_files)}")

    return yaml_path


if __name__ == "__main__":
    prepare_dataset()