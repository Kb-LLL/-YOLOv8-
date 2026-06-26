"""
CBAM (Convolutional Block Attention Module) 注意力机制模块

论文: "CBAM: Convolutional Block Attention Module" (ECCV 2018)
该模块结合了通道注意力（Channel Attention）和空间注意力（Spatial Attention），
能够自适应地强调重要特征并抑制无关特征。

适用于 YOLOv8 的 C2f 模块集成。
"""

import torch
import torch.nn as nn


class ChannelAttention(nn.Module):
    """
    通道注意力模块 (Channel Attention Module)

    通过全局平均池化和全局最大池化分别提取通道特征，
    使用共享 MLP 计算通道权重，最终通过 Sigmoid 输出注意力权重。
    """

    def __init__(self, in_channels: int, reduction: int = 16):
        """
        参数:
            in_channels: 输入特征图的通道数
            reduction: 通道降维比率（默认 16）
        """
        super(ChannelAttention, self).__init__()
        # 自适应通道数
        hidden_channels = max(in_channels // reduction, 16)

        # 共享 MLP：两个全连接层
        self.mlp = nn.Sequential(
            nn.Linear(in_channels, hidden_channels, bias=False),
            nn.ReLU(inplace=True),
            nn.Linear(hidden_channels, in_channels, bias=False),
        )

        # 全局池化
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.max_pool = nn.AdaptiveMaxPool2d(1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        前向传播:
            输入 x: [B, C, H, W]
            输出   : [B, C, 1, 1] 广播乘后的加权特征图
        """
        B, C, H, W = x.shape

        # 全局平均池化 -> MLP
        avg_out = self.avg_pool(x).view(B, C)  # [B, C]
        avg_out = self.mlp(avg_out)  # [B, C]

        # 全局最大池化 -> MLP
        max_out = self.max_pool(x).view(B, C)  # [B, C]
        max_out = self.mlp(max_out)  # [B, C]

        # 相加后经过 Sigmoid
        attention = torch.sigmoid(avg_out + max_out).view(B, C, 1, 1)  # [B, C, 1, 1]

        # 广播乘法：每个通道乘以其权重
        return x * attention


class SpatialAttention(nn.Module):
    """
    空间注意力模块 (Spatial Attention Module)

    在通道维度上做平均池化和最大池化，拼接后通过 7x7 卷积，
    最终使用 Sigmoid 生成空间注意力权重。
    """

    def __init__(self, kernel_size: int = 7):
        """
        参数:
            kernel_size: 卷积核大小（默认 7，必须为奇数）
        """
        super(SpatialAttention, self).__init__()

        assert kernel_size % 2 == 1, "卷积核大小必须为奇数"

        # 7x7 卷积层：输入 2 通道（avg+max），输出 1 通道
        self.conv = nn.Conv2d(2, 1, kernel_size, padding=kernel_size // 2, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        前向传播:
            输入 x: [B, C, H, W]
            输出   : [B, 1, H, W] 广播乘后的加权特征图
        """
        # 通道维度的平均池化和最大池化
        avg_out = torch.mean(x, dim=1, keepdim=True)  # [B, 1, H, W]
        max_out, _ = torch.max(x, dim=1, keepdim=True)  # [B, 1, H, W]

        # 拼接 -> 卷积 -> Sigmoid
        concat = torch.cat([avg_out, max_out], dim=1)  # [B, 2, H, W]
        attention = torch.sigmoid(self.conv(concat))  # [B, 1, H, W]

        return x * attention


class CBAM(nn.Module):
    """
    CBAM (Convolutional Block Attention Module)

    顺序组合：通道注意力 -> 空间注意力
    可以即插即用，嵌入到任何 CNN 架构中。
    """

    def __init__(self, in_channels: int, reduction: int = 16, spatial_kernel: int = 7):
        """
        参数:
            in_channels: 输入特征图的通道数
            reduction: 通道注意力降维比率
            spatial_kernel: 空间注意力卷积核大小
        """
        super(CBAM, self).__init__()
        self.channel_attention = ChannelAttention(in_channels, reduction)
        self.spatial_attention = SpatialAttention(spatial_kernel)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        前向传播:
            通道注意力 -> 空间注意力
        """
        x = self.channel_attention(x)
        x = self.spatial_attention(x)
        return x


class C2fWithCBAM(nn.Module):
    """
    集成 CBAM 的 C2f 模块（替换 YOLOv8 中的 C2f）

    在 YOLOv8 的 C2f 模块输出后插入 CBAM 注意力机制，
    增强特征表达能力。
    """

    def __init__(self, c1: int, c2: int, n: int = 1, shortcut: bool = True, e: float = 0.5):
        """
        参数:
            c1: 输入通道数
            c2: 输出通道数
            n:  Bottleneck 重复次数
            shortcut: 是否使用残差连接
            e: 扩展比率
        """
        super().__init__()
        self.c = int(c2 * e)  # 隐藏层通道数
        self.cv1 = nn.Conv2d(c1, 2 * self.c, 1, 1, 0, bias=False)
        self.cv2 = nn.Conv2d((2 + n) * self.c, c2, 1, 1, 0, bias=False)
        self.bn = nn.BatchNorm2d(2 * self.c)
        self.act = nn.SiLU(inplace=True)

        # Bottleneck 模块列表
        self.m = nn.ModuleList(
            [Bottleneck(self.c, self.c, shortcut) for _ in range(n)]
        )

        # 在 C2f 输出后插入 CBAM
        self.cbam = CBAM(c2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """前向传播：C2f -> CBAM"""
        y = self.cv1(x)
        y = self.act(self.bn(y))
        y = list(y.chunk(2, 1))
        y.extend(m(y[-1]) for m in self.m)
        y = self.cv2(torch.cat(y, 1))
        # 应用 CBAM 注意力
        y = self.cbam(y)
        return y


class Bottleneck(nn.Module):
    """
    YOLOv8 标准 Bottleneck 模块

    包含两个卷积层，可选残差连接。
    """

    def __init__(self, c1: int, c2: int, shortcut: bool = True):
        super().__init__()
        self.cv1 = nn.Conv2d(c1, c2, 3, 1, 1, bias=False)
        self.cv2 = nn.Conv2d(c2, c2, 3, 1, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(c2)
        self.bn2 = nn.BatchNorm2d(c2)
        self.act = nn.SiLU(inplace=True)
        self.add = shortcut and c1 == c2

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """前向传播"""
        y = self.act(self.bn1(self.cv1(x)))
        y = self.bn2(self.cv2(y))
        return x + y if self.add else self.act(y)


def add_cbam_to_yolo(model: nn.Module) -> nn.Module:
    """
    将 CBAM 注意力模块添加到 YOLOv8 模型中。

    遍历 YOLOv8 模型的所有模块，在指定的 C2f 模块后插入 CBAM。
    这里选择在模型检测头之前的几个层插入。

    参数:
        model: YOLOv8 模型对象

    返回:
        添加了 CBAM 的模型
    """
    # YOLOv8 模型结构通常为:
    # model.model 包含 nn.Sequential 的模块列表
    # 我们在最后几个 C2f 模块后插入 CBAM

    if not hasattr(model, 'model'):
        print("警告: 未检测到 model.model 属性，跳过 CBAM 添加")
        return model

    layers = model.model

    # 在适当位置插入 CBAM
    # 对于 YOLOv8n, 在第 8 层（索引从0开始）后的C2f模块添加CBAM
    # 具体插入位置需要看实际模型结构
    insert_positions = [6, 7, 8]  # 在较深的层插入

    new_layers = []
    for i, layer in enumerate(layers):
        new_layers.append(layer)
        if i in insert_positions:
            # 获取当前层的输出通道数
            if hasattr(layer, 'cv2') and hasattr(layer.cv2, 'out_channels'):
                out_channels = layer.cv2.out_channels
            elif hasattr(layer, 'cv2') and hasattr(layer.cv2, 'weight'):
                out_channels = layer.cv2.weight.shape[0]
            else:
                # 默认通道数
                out_channels = 256
            # 插入 CBAM
            cbam = CBAM(out_channels)
            new_layers.append(cbam)

    # 更新模型
    model.model = nn.Sequential(*new_layers)
    print(f"CBAM 注意力已添加到 {len(insert_positions)} 个 C2f 模块之后")

    return model


if __name__ == "__main__":
    """测试 CBAM 模块"""
    # 测试输入: [Batch, Channel, Height, Width]
    test_input = torch.randn(4, 64, 32, 32)

    # 测试通道注意力
    ca = ChannelAttention(64)
    ca_output = ca(test_input)
    print(f"通道注意力输出形状: {ca_output.shape}")

    # 测试空间注意力
    sa = SpatialAttention()
    sa_output = sa(test_input)
    print(f"空间注意力输出形状: {sa_output.shape}")

    # 测试完整 CBAM
    cbam = CBAM(64)
    cbam_output = cbam(test_input)
    print(f"CBAM 输出形状: {cbam_output.shape}")

    # 测试 C2fWithCBAM
    c2f_cbam = C2fWithCBAM(64, 128)
    c2f_output = c2f_cbam(test_input)
    print(f"C2fWithCBAM 输出形状: {c2f_output.shape}")

    print("CBAM 模块测试通过!")