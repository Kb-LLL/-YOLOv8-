"""
YOLOv8 垃圾分类推理模块

支持:
    1. 单张图片检测
    2. 批量图片检测
    3. 视频检测
    4. 摄像头实时检测
    5. 结果可视化与导出

使用方式:
    # 单张图片检测
    python predict.py --source path/to/image.jpg

    # 批量图片检测
    python predict.py --source path/to/images/

    # 视频检测
    python predict.py --source path/to/video.mp4

    # 摄像头实时检测
    python predict.py --source 0
"""

import os
import sys
import cv2
import torch
import numpy as np
import argparse
import time
from pathlib import Path

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ultralytics import YOLO


# ==================== 配置参数 ====================

class PredictConfig:
    """推理配置类"""

    # 模型权重路径
    WEIGHTS_PATH = r"D:/DWY/GarbageDetectionSystem/weights/best.pt"

    # 类别名称
    CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
    NUM_CLASSES = len(CLASSES)

    # 每个类别的颜色 (BGR 格式)
    COLORS = [
        (0, 0, 255),     # 红 - cardboard
        (0, 255, 0),     # 绿 - glass
        (255, 0, 0),     # 蓝 - metal
        (0, 255, 255),   # 黄 - paper
        (255, 0, 255),   # 紫 - plastic
        (255, 255, 0),   # 青 - trash
    ]

    # 推理参数
    CONF_THRESHOLD = 0.25
    IOU_THRESHOLD = 0.45
    IMG_SIZE = 640
    DEVICE = 0 if torch.cuda.is_available() else "cpu"

    # 输出目录
    OUTPUT_DIR = r"D:/DWY/GarbageDetectionSystem/results/predictions"


class GarbageDetector:
    """
    垃圾分类检测器

    封装 YOLOv8 模型推理功能，提供统一的检测接口。
    """

    def __init__(self, cfg: PredictConfig = None):
        """
        初始化检测器

        参数:
            cfg: 配置对象，默认使用 PredictConfig
        """
        self.cfg = cfg or PredictConfig()
        self.model = None
        self._load_model()

    def _load_model(self):
        """加载 YOLOv8 模型"""
        if not os.path.exists(self.cfg.WEIGHTS_PATH):
            print(f"错误: 模型权重不存在: {self.cfg.WEIGHTS_PATH}")
            print("请先运行 train.py 训练模型")
            sys.exit(1)

        print(f"正在加载模型: {self.cfg.WEIGHTS_PATH}")
        self.model = YOLO(self.cfg.WEIGHTS_PATH)
        print(f"模型加载成功! 设备: {self.cfg.DEVICE}")
        print(f"类别数: {self.cfg.NUM_CLASSES}")
        print(f"类别: {self.cfg.CLASSES}")

    def detect_image(self, image_path: str, save_result: bool = True) -> dict:
        """
        检测单张图片

        参数:
            image_path: 图片路径
            save_result: 是否保存结果图片

        返回:
            {
                "image_path": 原图路径,
                "detections": [
                    {
                        "class_id": int,
                        "class_name": str,
                        "confidence": float,
                        "bbox": [x1, y1, x2, y2],
                    },
                    ...
                ],
                "num_detections": int,
                "class_counts": {class_name: count},
                "inference_time": float,
                "result_path": 结果保存路径或 None,
            }
        """
        if not os.path.exists(image_path):
            return {"error": f"图片不存在: {image_path}"}

        # 记录推理时间
        start_time = time.time()

        # 模型推理
        results = self.model(
            image_path,
            conf=self.cfg.CONF_THRESHOLD,
            iou=self.cfg.IOU_THRESHOLD,
            imgsz=self.cfg.IMG_SIZE,
            device=self.cfg.DEVICE,
            verbose=False,
        )

        inference_time = time.time() - start_time

        # 解析检测结果
        detections = []
        class_counts = {name: 0 for name in self.cfg.CLASSES}

        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            confs = results[0].boxes.conf.cpu().numpy()
            cls_ids = results[0].boxes.cls.cpu().numpy().astype(int)

            for i in range(len(boxes)):
                class_id = int(cls_ids[i])
                class_name = self.cfg.CLASSES[class_id] if class_id < self.cfg.NUM_CLASSES else "unknown"
                confidence = float(confs[i])
                bbox = boxes[i].tolist()

                detections.append({
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": confidence,
                    "bbox": bbox,
                })
                if class_name in class_counts:
                    class_counts[class_name] += 1

        # 保存结果图片
        result_path = None
        if save_result and len(results) > 0:
            os.makedirs(self.cfg.OUTPUT_DIR, exist_ok=True)
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            result_path = os.path.join(self.cfg.OUTPUT_DIR, f"{base_name}_result.jpg")

            # 使用 YOLO 自带的绘制功能
            result_img = results[0].plot()
            cv2.imwrite(result_path, result_img)

        return {
            "image_path": image_path,
            "detections": detections,
            "num_detections": len(detections),
            "class_counts": class_counts,
            "inference_time": inference_time,
            "result_path": result_path,
        }

    def detect_batch(self, image_dir: str, save_result: bool = True) -> list:
        """
        批量检测图片

        参数:
            image_dir: 图片目录路径
            save_result: 是否保存结果图片

        返回:
            每个图片的检测结果列表
        """
        if not os.path.exists(image_dir):
            print(f"错误: 目录不存在: {image_dir}")
            return []

        # 获取所有图片文件
        valid_extensions = {".jpg", ".jpeg", ".png", ".bmp"}
        image_paths = []
        for fname in os.listdir(image_dir):
            ext = os.path.splitext(fname)[1].lower()
            if ext in valid_extensions:
                image_paths.append(os.path.join(image_dir, fname))

        if len(image_paths) == 0:
            print(f"错误: 目录中没有图片: {image_dir}")
            return []

        print(f"批量检测 {len(image_paths)} 张图片...")

        results_list = []
        total_time = 0

        for img_path in image_paths:
            result = self.detect_image(img_path, save_result)
            results_list.append(result)
            total_time += result.get("inference_time", 0)
            class_counts = result.get("class_counts", {})
            det_count = result.get("num_detections", 0)
            print(f"  [{os.path.basename(img_path)}] 检测到 {det_count} 个目标 | "
                  f"耗时: {result['inference_time']:.3f}s")

        avg_time = total_time / len(image_paths) if image_paths else 0
        print(f"\n批量检测完成! 平均推理时间: {avg_time:.3f}s/张")
        print(f"结果保存在: {self.cfg.OUTPUT_DIR}")

        return results_list

    def detect_video(self, video_path: str, save_result: bool = True):
        """
        检测视频

        参数:
            video_path: 视频文件路径
            save_result: 是否保存结果视频
        """
        if not os.path.exists(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return

        # 打开视频
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"错误: 无法打开视频: {video_path}")
            return

        # 获取视频信息
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        print(f"视频信息: {os.path.basename(video_path)}")
        print(f"  分辨率: {width}x{height} | FPS: {fps} | 总帧数: {total_frames}")

        # 准备保存输出视频
        out_writer = None
        if save_result:
            os.makedirs(self.cfg.OUTPUT_DIR, exist_ok=True)
            output_path = os.path.join(
                self.cfg.OUTPUT_DIR,
                f"result_{os.path.splitext(os.path.basename(video_path))[0]}.mp4"
            )
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"结果视频将保存到: {output_path}")

        # 逐帧处理
        frame_count = 0
        total_inference_time = 0

        print("开始视频检测 (按 'q' 键退出)...")

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1

            # 模型推理
            start_time = time.time()
            results = self.model(
                frame,
                conf=self.cfg.CONF_THRESHOLD,
                iou=self.cfg.IOU_THRESHOLD,
                imgsz=self.cfg.IMG_SIZE,
                device=self.cfg.DEVICE,
                verbose=False,
            )
            inference_time = time.time() - start_time
            total_inference_time += inference_time

            # 绘制检测结果
            if len(results) > 0:
                annotated_frame = results[0].plot()
            else:
                annotated_frame = frame.copy()

            # 显示 FPS
            fps_text = f"FPS: {1.0 / inference_time:.1f}" if inference_time > 0 else "FPS: --"
            cv2.putText(
                annotated_frame, fps_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2,
            )

            # 保存帧
            if out_writer:
                out_writer.write(annotated_frame)

            # 显示结果
            cv2.imshow("YOLOv8 垃圾分类视频检测", annotated_frame)

            # 按 'q' 或 'ESC' 退出
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                print("用户中断检测")
                break

            # 打印进度
            if frame_count % 30 == 0:
                progress = frame_count / total_frames * 100
                print(f"  进度: {progress:.1f}% ({frame_count}/{total_frames}) | "
                      f"平均耗时: {total_inference_time / frame_count:.3f}s")

        # 清理资源
        cap.release()
        if out_writer:
            out_writer.release()
        cv2.destroyAllWindows()

        avg_time = total_inference_time / frame_count if frame_count > 0 else 0
        print(f"\n视频检测完成!")
        print(f"  处理帧数: {frame_count}/{total_frames}")
        print(f"  平均推理时间: {avg_time:.3f}s")
        print(f"  平均 FPS: {1.0 / avg_time:.1f}" if avg_time > 0 else "")

    def detect_camera(self, camera_id: int = 0, save_result: bool = False):
        """
        摄像头实时检测

        参数:
            camera_id: 摄像头 ID（默认 0 为内置摄像头）
            save_result: 是否保存录制视频
        """
        # 打开摄像头
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print(f"错误: 无法打开摄像头 {camera_id}")
            return

        # 获取摄像头信息
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"摄像头信息: ID={camera_id}")
        print(f"  分辨率: {width}x{height} | FPS: {fps}")

        # 准备视频录制
        out_writer = None
        if save_result:
            os.makedirs(self.cfg.OUTPUT_DIR, exist_ok=True)
            output_path = os.path.join(
                self.cfg.OUTPUT_DIR,
                f"camera_recording_{time.strftime('%Y%m%d_%H%M%S')}.mp4"
            )
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"录制视频将保存到: {output_path}")

        frame_count = 0
        print("\n启动摄像头实时检测 (按 'q' 键退出)...")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("无法获取摄像头画面")
                break

            frame_count += 1

            # 模型推理
            start_time = time.time()
            results = self.model(
                frame,
                conf=self.cfg.CONF_THRESHOLD,
                iou=self.cfg.IOU_THRESHOLD,
                imgsz=self.cfg.IMG_SIZE,
                device=self.cfg.DEVICE,
                verbose=False,
            )
            inference_time = time.time() - start_time

            # 绘制检测结果
            if len(results) > 0:
                annotated_frame = results[0].plot()
            else:
                annotated_frame = frame.copy()

            # 叠加信息
            fps_text = f"FPS: {1.0 / inference_time:.1f}" if inference_time > 0 else "FPS: --"
            cv2.putText(
                annotated_frame, f"YOLOv8 垃圾分类 | {fps_text}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2,
            )

            # 录制
            if out_writer:
                out_writer.write(annotated_frame)

            # 显示
            cv2.imshow("YOLOv8 垃圾分类 - 摄像头实时检测", annotated_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                print("用户退出摄像头检测")
                break

        # 清理
        cap.release()
        if out_writer:
            out_writer.release()
        cv2.destroyAllWindows()

        print(f"\n摄像头检测结束，共处理 {frame_count} 帧")

    def detect(self, source: str, save_result: bool = True):
        """
        通用检测接口：根据输入源自动选择检测方式

        参数:
            source: 输入源（图片路径/目录路径/视频路径/摄像头ID）
            save_result: 是否保存结果
        """
        # 判断输入源类型
        if source.isdigit():
            # 摄像头
            camera_id = int(source)
            print(f"检测模式: 摄像头 (ID={camera_id})")
            self.detect_camera(camera_id, save_result)

        elif os.path.isdir(source):
            # 批量图片
            print(f"检测模式: 批量图片")
            self.detect_batch(source, save_result)

        elif os.path.isfile(source):
            ext = os.path.splitext(source)[1].lower()
            video_extensions = {".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv"}

            if ext in video_extensions:
                # 视频
                print(f"检测模式: 视频")
                self.detect_video(source, save_result)
            else:
                # 单张图片
                print(f"检测模式: 单张图片")
                result = self.detect_image(source, save_result)

                if "error" in result:
                    print(f"错误: {result['error']}")
                else:
                    print(f"\n检测结果: {os.path.basename(source)}")
                    print(f"  检测到 {result['num_detections']} 个目标")
                    print(f"  推理时间: {result['inference_time']:.3f}s")
                    for det in result["detections"]:
                        print(f"    {det['class_name']}: {det['confidence']:.3f}")
                    if result["class_counts"]:
                        print(f"  各类别数量:")
                        for cls_name, count in result["class_counts"].items():
                            if count > 0:
                                print(f"    {cls_name}: {count}")
                    if result["result_path"]:
                        print(f"  结果已保存: {result['result_path']}")
        else:
            print(f"错误: 无效的输入源: {source}")
            print("支持的输入源: 图片路径、目录路径、视频路径、摄像头ID(0)")

    def get_detection_result(self, image: np.ndarray) -> list:
        """
        获取图像检测结果（供 GUI 调用）

        参数:
            image: 输入图像 (numpy array, BGR)

        返回:
            检测结果列表 [{"class_name", "confidence", "bbox", "class_id"}, ...]
        """
        results = self.model(
            image,
            conf=self.cfg.CONF_THRESHOLD,
            iou=self.cfg.IOU_THRESHOLD,
            imgsz=self.cfg.IMG_SIZE,
            device=self.cfg.DEVICE,
            verbose=False,
        )

        detections = []
        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            confs = results[0].boxes.conf.cpu().numpy()
            cls_ids = results[0].boxes.cls.cpu().numpy().astype(int)

            for i in range(len(boxes)):
                class_id = int(cls_ids[i])
                class_name = self.cfg.CLASSES[class_id] if class_id < self.cfg.NUM_CLASSES else "unknown"
                detections.append({
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": float(confs[i]),
                    "bbox": boxes[i].tolist(),
                })

        return detections

    def draw_detections(self, image: np.ndarray, detections: list) -> np.ndarray:
        """
        在图像上绘制检测结果（供 GUI 调用）

        参数:
            image: 输入图像 (BGR)
            detections: 检测结果列表

        返回:
            绘制了检测框的图像
        """
        result_img = image.copy()

        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
            class_id = det["class_id"]
            color = self.cfg.COLORS[class_id % len(self.cfg.COLORS)]
            label = f"{det['class_name']}: {det['confidence']:.2f}"

            # 绘制边界框
            cv2.rectangle(result_img, (x1, y1), (x2, y2), color, 2)

            # 绘制标签背景
            (label_w, label_h), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            cv2.rectangle(
                result_img,
                (x1, y1 - label_h - 5),
                (x1 + label_w + 5, y1),
                color,
                -1,
            )

            # 绘制标签文字
            cv2.putText(
                result_img,
                label,
                (x1 + 3, y1 - 3),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
            )

        return result_img


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="YOLOv8 垃圾分类推理模块")
    parser.add_argument(
        "--source", "-s",
        type=str,
        default=None,
        help="输入源: 图片路径、目录路径、视频路径、摄像头ID(0)",
    )
    parser.add_argument(
        "--weights", "-w",
        type=str,
        default=None,
        help="模型权重路径",
    )
    parser.add_argument(
        "--conf", "-c",
        type=float,
        default=None,
        help="置信度阈值",
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=None,
        help="IoU 阈值",
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=None,
        help="输入图像尺寸",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="不保存结果",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    # 配置
    cfg = PredictConfig()
    if args.weights:
        cfg.WEIGHTS_PATH = args.weights
    if args.conf:
        cfg.CONF_THRESHOLD = args.conf
    if args.iou:
        cfg.IOU_THRESHOLD = args.iou
    if args.imgsz:
        cfg.IMG_SIZE = args.imgsz

    # 创建检测器
    detector = GarbageDetector(cfg)

    # 如果没有指定输入源，显示帮助
    if args.source is None:
        print("\n使用方式:")
        print("  # 单张图片检测")
        print('  python predict.py --source "path/to/image.jpg"')
        print("")
        print("  # 批量图片检测")
        print('  python predict.py --source "path/to/images/"')
        print("")
        print("  # 视频检测")
        print('  python predict.py --source "path/to/video.mp4"')
        print("")
        print("  # 摄像头实时检测")
        print("  python predict.py --source 0")
        print("")
        print("可选参数:")
        print("  --weights, -w  模型权重路径")
        print("  --conf, -c     置信度阈值 (默认: 0.25)")
        print("  --iou          IoU 阈值 (默认: 0.45)")
        print("  --imgsz        输入图像尺寸 (默认: 640)")
        print("  --no-save      不保存结果")
        sys.exit(0)

    # 执行检测
    detector.detect(args.source, save_result=not args.no_save)