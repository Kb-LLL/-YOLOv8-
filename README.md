# 基于 YOLOv8 的垃圾分类智能检测系统

## 项目简介

本项目是一个基于 **YOLOv8** 目标检测算法的垃圾分类智能检测系统，结合 **CBAM（Convolutional Block Attention Module）** 注意力机制，实现对 **6 类生活垃圾**（cardboard、glass、metal、paper、plastic、trash）的自动识别与分类。

项目包含完整的数据预处理、模型训练、性能评估、推理部署和图形界面交互模块，适合作为本科毕业设计或课程设计的完整参考实现。

## 项目结构

```
GarbageDetectionSystem/
├── data/                    # 数据集目录（预处理后的 YOLO 格式数据）
├── models/                  # 模型定义
├── utils/                   # 工具模块
│   ├── __init__.py          # 工具包初始化
│   ├── dataset_prepare.py   # 数据集预处理脚本
│   └── visualization.py     # 可视化工具（Loss曲线、PR曲线、混淆矩阵）
├── results/                 # 训练结果与评估报告
├── weights/                 # 模型权重文件
├── cbam.py                  # CBAM 注意力机制模块
├── train.py                 # 模型训练脚本
├── test.py                  # 模型测试评估脚本
├── predict.py               # 推理模块（单图/批量/视频/摄像头）
├── gui.py                   # PyQt5 图形界面
├── requirements.txt         # 项目依赖
└── README.md                # 项目说明文档
```

## 环境要求

| 组件 | 版本/规格 |
|------|-----------|
| 操作系统 | Windows 11 |
| Python | 3.12 |
| CUDA | 12.x（推荐） |
| GPU | NVIDIA RTX 4060 Laptop 8GB（或同等算力显卡） |
| 深度学习框架 | PyTorch 2.x |
| 目标检测框架 | Ultralytics YOLOv8 (yolo26) |

## 安装与配置

### 1. 创建 Conda 环境

```bash
conda create -n garbage_detection python=3.12
conda activate garbage_detection
```

### 2. 安装 PyTorch（GPU 版本）

```bash
# CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. 安装项目依赖

```bash
cd GarbageDetectionSystem
pip install -r requirements.txt
```

### 4. 安装 YOLOv8

```bash
pip install ultralytics
```

## 数据集说明

### 数据集结构

原始数据存放于 `D:/DWY/data/`，按类别分 6 个文件夹：

```
D:/DWY/data/
├── cardboard/      # 纸板
├── glass/          # 玻璃
├── metal/          # 金属
├── paper/          # 纸张
├── plastic/        # 塑料
└── trash/          # 其他垃圾
```

数据集总量约 2500 张图片，类别分布较为均衡。

### 数据预处理

运行数据预处理脚本：

```bash
python utils/dataset_prepare.py
```

预处理流程：
1. **扫描原始数据**：读取分类文件夹中的图片
2. **生成 YOLO 格式标注**：为每张图片生成包含类别和边界框的标注文件（.txt）
3. **数据集划分**：训练集 70%，验证集 20%，测试集 10%（分层抽样）
4. **图像预处理**：
   - Resize 到 640×640 像素
   - 像素值归一化
   - 数据增强（训练集）：随机翻转、旋转、亮度调整、对比度调整
5. **生成 data.yaml**：YOLO 训练所需的配置文件

## 模型架构

### YOLOv8n

YOLOv8 是 Ultralytics 公司推出的新一代目标检测算法，主要特点：
- **C2f 模块**：跨阶段部分连接（CSP）的改进版本，增强梯度流动性
- **Anchor-Free**：无锚框检测头，简化后处理流程
- **Task-Aligned Assigner**：任务对齐的正样本分配策略
- **Decoupled Head**：解耦检测头，分类和回归分支独立优化

### CBAM 注意力机制

CBAM（Convolutional Block Attention Module）通过串联通道注意力和空间注意力，增强特征表达能力：

1. **通道注意力模块（CAM）**：利用全局平均池化和最大池化提取通道特征，通过共享 MLP 计算通道权重
2. **空间注意力模块（SAM）**：在通道维度上做池化操作，通过 7×7 卷积生成空间注意力图

CBAM 插入到 YOLOv8 的深层 C2f 模块之后，帮助模型更关注目标区域，抑制背景干扰。

## 训练说明

### 启动训练

```bash
python train.py
```

### 训练配置

| 超参数 | 值 |
|--------|-----|
| 预训练模型 | YOLOv8n |
| 输入尺寸 | 640×640 |
| 批量大小 | 16 |
| 训练轮数 | 100 |
| 学习率 | 0.001 |
| 优化器 | AdamW |
| 权重衰减 | 0.0005 |
| 早停耐心值 | 20 |
| 学习率调度 | Cosine Annealing |
| 数据增强 | Mosaic, MixUp, 翻转, 旋转, HSV 调整 |

### 训练输出

- `results/` 目录：训练日志、图表、模型权重
- `weights/best.pt`：验证集上表现最佳的模型
- `weights/last.pt`：最后一轮的模型
- 训练曲线：Loss 曲线、Precision、Recall、mAP@0.5

## 模型评估

### 运行测试

```bash
python test.py
```

### 评估指标

- **Precision（精确率）**：预测为正样本中实际为正的比例
- **Recall（召回率）**：实际为正样本中被正确预测的比例
- **mAP@0.5**：IoU 阈值为 0.5 时的平均精度均值
- **F1-Score**：精确率和召回率的调和平均值
- **混淆矩阵**：各类别分类结果的详细分析
- **PR 曲线**：精确率-召回率曲线

## 推理部署

### 命令行推理

```bash
# 单张图片检测
python predict.py --source "path/to/image.jpg"

# 批量图片检测
python predict.py --source "path/to/images/"

# 视频检测
python predict.py --source "path/to/video.mp4"

# 摄像头实时检测
python predict.py --source 0
```

### 可选参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--source` / `-s` | 输入源路径 | 必填 |
| `--weights` / `-w` | 模型权重路径 | `weights/best.pt` |
| `--conf` / `-c` | 置信度阈值 | 0.25 |
| `--iou` | IoU 阈值 | 0.45 |
| `--imgsz` | 输入图像尺寸 | 640 |
| `--no-save` | 不保存结果 | False |

### GUI 界面

启动图形界面：

```bash
python gui.py
```

GUI 功能：
- **左侧面板**：上传图片、上传视频、摄像头检测、开始/停止检测、导出结果
- **右侧面板**：图像/视频显示区域、检测结果表格（类别、置信度、边界框、数量统计）
- **检测设置**：可调节置信度阈值和 IoU 阈值

## 实验结果

### 训练曲线

训练过程中的损失函数下降曲线和精度指标曲线保存在 `results/` 目录中。

### 性能指标

| 指标 | 说明 |
|------|------|
| mAP@0.5 | 训练完成后输出 |
| Precision | 训练完成后输出 |
| Recall | 训练完成后输出 |
| F1-Score | 训练完成后输出 |

## 常见问题

### 1. 模型加载失败

确保 `weights/best.pt` 文件存在。如果不存在，需要先运行 `python train.py` 进行训练。

### 2. CUDA 内存不足

降低 batch_size（如改为 8）或使用更小的模型（YOLOv8n）。

### 3. 数据集预处理报错

检查原始数据路径 `D:/DWY/data/` 是否存在且包含正确的分类文件夹。

### 4. GUI 界面无法启动

确保已安装 PyQt5：`pip install PyQt5`

## 引用

```bibtex
@article{ultralytics2023yolov8,
  title={Ultralytics YOLOv8},
  author={Ultralytics},
  year={2023},
  url={https://github.com/ultralytics/ultralytics}
}

@article{woo2018cbam,
  title={CBAM: Convolutional Block Attention Module},
  author={Woo, Sanghyun and Park, Jongchan and Lee, Joon-Young and Kweon, In So},
  journal={ECCV},
  year={2018}
}
```

## 许可证

本项目仅供学习和研究使用。