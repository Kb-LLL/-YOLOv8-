"""
YOLOv8 垃圾分类智能检测系统 - PyQt5 GUI 界面

功能:
    1. 图片上传与检测
    2. 视频上传与检测
    3. 摄像头实时检测
    4. 显示检测结果（类别、置信度、数量）
    5. 导出检测结果图片

界面布局:
    ┌─────────────────────────────────┐
    │  垃圾分类智能检测系统               │
    ├──────────┬──────────────────────┤
    │ 控制面板  │   检测结果显示区域       │
    │          │                      │
    │ [上传图片]│   [图像/视频显示]       │
    │ [上传视频]│                      │
    │ [摄像头]  │                      │
    │ [开始检测]│   ──────────────      │
    │          │   检测结果列表          │
    │ [导出结果]│   类别 | 置信度 | 数量   │
    └──────────┴──────────────────────┘

使用方式:
    python gui.py
"""

import os
import sys
import cv2
import numpy as np
from pathlib import Path
from threading import Thread
from queue import Queue
import time

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTextEdit, QSplitter,
    QGroupBox, QGridLayout, QScrollArea, QFrame, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar,
    QComboBox, QCheckBox, QSpinBox,
)
from PyQt5.QtCore import (
    Qt, QThread, pyqtSignal, QTimer, QRect,
)
from PyQt5.QtGui import (
    QImage, QPixmap, QFont, QColor, QPalette, QIcon,
)

from predict import GarbageDetector, PredictConfig


# ==================== 样式表 ====================

STYLE_SHEET = """
QMainWindow {
    background-color: #f0f0f0;
}
QGroupBox {
    font-weight: bold;
    border: 2px solid #cccccc;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    background-color: white;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}
QPushButton {
    background-color: #4a90d9;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #357abd;
}
QPushButton:pressed {
    background-color: #2a5f9e;
}
QPushButton:disabled {
    background-color: #cccccc;
    color: #888888;
}
QPushButton#btnCamera {
    background-color: #27ae60;
}
QPushButton#btnCamera:hover {
    background-color: #219a52;
}
QPushButton#btnExport {
    background-color: #e67e22;
}
QPushButton#btnExport:hover {
    background-color: #d35400;
}
QPushButton#btnStop {
    background-color: #e74c3c;
}
QPushButton#btnStop:hover {
    background-color: #c0392b;
}
QTableWidget {
    border: 1px solid #dddddd;
    border-radius: 5px;
    background-color: white;
    gridline-color: #eeeeee;
}
QTableWidget::item {
    padding: 5px;
}
QHeaderView::section {
    background-color: #4a90d9;
    color: white;
    padding: 6px;
    border: none;
    font-weight: bold;
}
QTextEdit {
    border: 1px solid #dddddd;
    border-radius: 5px;
    background-color: white;
    padding: 5px;
}
QLabel#statusLabel {
    color: #555555;
    font-size: 12px;
}
"""


# ==================== 工作线程 ====================

class DetectionThread(QThread):
    """
    检测工作线程

    在后台进行模型推理，避免阻塞 GUI 界面。
    """

    # 信号定义
    update_image = pyqtSignal(np.ndarray)  # 更新显示图像
    update_results = pyqtSignal(list)       # 更新检测结果列表
    update_status = pyqtSignal(str)         # 更新状态信息
    finished = pyqtSignal()                 # 检测完成

    def __init__(self, detector: GarbageDetector, source_type: str, source_data):
        """
        参数:
            detector: 垃圾检测器实例
            source_type: 输入源类型 ('image', 'video', 'camera')
            source_data: 输入源数据
                - 'image': 图片路径
                - 'video': 视频路径
                - 'camera': 摄像头 ID
        """
        super().__init__()
        self.detector = detector
        self.source_type = source_type
        self.source_data = source_data
        self.is_running = True

    def run(self):
        """线程运行主函数"""
        if self.source_type == "image":
            self._process_image()
        elif self.source_type == "video":
            self._process_video()
        elif self.source_type == "camera":
            self._process_camera()

        self.finished.emit()

    def stop(self):
        """停止检测"""
        self.is_running = False

    def _process_image(self):
        """处理单张图片"""
        image_path = self.source_data

        self.update_status.emit("正在检测图片...")

        # 读取图片
        img = cv2.imread(image_path)
        if img is None:
            self.update_status.emit(f"错误: 无法读取图片 {image_path}")
            return

        # 显示原始图片
        self.update_image.emit(img)

        # 执行检测
        detections = self.detector.get_detection_result(img)

        # 绘制检测结果
        result_img = self.detector.draw_detections(img, detections)
        self.update_image.emit(result_img)

        # 更新检测结果
        self.update_results.emit(detections)

        self.update_status.emit(
            f"图片检测完成! 检测到 {len(detections)} 个目标"
        )

    def _process_video(self):
        """处理视频文件"""
        video_path = self.source_data

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            self.update_status.emit(f"错误: 无法打开视频 {video_path}")
            return

        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        self.update_status.emit(f"开始视频检测 ({total_frames} 帧, {fps} FPS)")

        frame_count = 0
        while self.is_running:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1

            # 检测
            detections = self.detector.get_detection_result(frame)
            result_img = self.detector.draw_detections(frame, detections)

            # 添加视频信息
            cv2.putText(
                result_img,
                f"Frame: {frame_count}/{total_frames}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # 更新显示
            self.update_image.emit(result_img)

            # 每 30 帧更新一次状态
            if frame_count % 30 == 0:
                self.update_status.emit(
                    f"视频检测中... {frame_count}/{total_frames} "
                    f"({frame_count / total_frames * 100:.1f}%)"
                )

            # 控制帧率
            time.sleep(1.0 / fps)

        cap.release()
        self.update_status.emit(f"视频检测完成! 共处理 {frame_count} 帧")

    def _process_camera(self):
        """摄像头实时检测"""
        camera_id = self.source_data

        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            self.update_status.emit(f"错误: 无法打开摄像头")
            return

        self.update_status.emit("摄像头已开启，开始实时检测...")

        frame_count = 0
        fps_counter = 0
        fps_start_time = time.time()
        current_fps = 0

        while self.is_running:
            ret, frame = cap.read()
            if not ret:
                self.update_status.emit("无法获取摄像头画面")
                break

            frame_count += 1
            fps_counter += 1

            # 计算 FPS
            elapsed = time.time() - fps_start_time
            if elapsed >= 1.0:
                current_fps = fps_counter / elapsed
                fps_counter = 0
                fps_start_time = time.time()

            # 检测
            detections = self.detector.get_detection_result(frame)
            result_img = self.detector.draw_detections(frame, detections)

            # 添加信息
            cv2.putText(
                result_img,
                f"Camera | FPS: {current_fps:.1f} | Detections: {len(detections)}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # 更新显示（降低更新频率以节省性能）
            self.update_image.emit(result_img)
            self.update_results.emit(detections)

            # 控制帧率
            time.sleep(0.03)  # ~30 FPS

        cap.release()
        self.update_status.emit(f"摄像头检测结束，共处理 {frame_count} 帧")


# ==================== 主窗口 ====================

class MainWindow(QMainWindow):
    """垃圾分类检测系统主窗口"""

    def __init__(self):
        super().__init__()
        self.detector = None
        self.current_image = None
        self.current_detections = []
        self.detection_thread = None
        self.is_camera_running = False
        self.is_video_running = False

        # 初始化检测器
        self._init_detector()

        # 初始化界面
        self._init_ui()

    def _init_detector(self):
        """初始化检测器"""
        try:
            cfg = PredictConfig()
            # 检查模型是否存在
            if os.path.exists(cfg.WEIGHTS_PATH):
                self.detector = GarbageDetector(cfg)
            else:
                self.detector = None
        except Exception as e:
            print(f"检测器初始化失败: {e}")
            self.detector = None

    def _init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("基于 YOLOv8 的垃圾分类智能检测系统")
        self.setGeometry(100, 100, 1400, 800)
        self.setMinimumSize(1000, 600)

        # 设置样式
        self.setStyleSheet(STYLE_SHEET)

        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # 设置分割器
        splitter = QSplitter(Qt.Horizontal)

        # 左侧控制面板
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)

        # 右侧显示面板
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)

        # 设置分割比例
        splitter.setSizes([350, 1050])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

    def _create_left_panel(self) -> QWidget:
        """创建左侧控制面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # 标题
        title_label = QLabel("垃圾分类检测系统")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50; padding: 10px;")
        layout.addWidget(title_label)

        # 模型状态
        model_group = QGroupBox("模型状态")
        model_layout = QVBoxLayout(model_group)
        self.model_status_label = QLabel(
            "✅ 模型已加载" if self.detector else "❌ 模型未加载"
        )
        self.model_status_label.setStyleSheet(
            "color: green; font-size: 13px;" if self.detector else "color: red; font-size: 13px;"
        )
        model_layout.addWidget(self.model_status_label)
        layout.addWidget(model_group)

        # 输入源选择
        input_group = QGroupBox("输入源")
        input_layout = QVBoxLayout(input_group)
        input_layout.setSpacing(8)

        # 上传图片按钮
        self.btn_image = QPushButton("📁 上传图片")
        self.btn_image.clicked.connect(self.on_upload_image)
        input_layout.addWidget(self.btn_image)

        # 上传视频按钮
        self.btn_video = QPushButton("🎬 上传视频")
        self.btn_video.clicked.connect(self.on_upload_video)
        input_layout.addWidget(self.btn_video)

        # 摄像头检测按钮
        self.btn_camera = QPushButton("📷 摄像头检测")
        self.btn_camera.setObjectName("btnCamera")
        self.btn_camera.clicked.connect(self.on_toggle_camera)
        input_layout.addWidget(self.btn_camera)

        layout.addWidget(input_group)

        # 检测控制
        control_group = QGroupBox("检测控制")
        control_layout = QVBoxLayout(control_group)
        control_layout.setSpacing(8)

        # 开始检测按钮
        self.btn_detect = QPushButton("▶ 开始检测")
        self.btn_detect.setObjectName("btnDetect")
        self.btn_detect.clicked.connect(self.on_start_detection)
        self.btn_detect.setEnabled(False)
        control_layout.addWidget(self.btn_detect)

        # 停止检测按钮
        self.btn_stop = QPushButton("⏹ 停止检测")
        self.btn_stop.setObjectName("btnStop")
        self.btn_stop.clicked.connect(self.on_stop_detection)
        self.btn_stop.setEnabled(False)
        control_layout.addWidget(self.btn_stop)

        # 导出结果按钮
        self.btn_export = QPushButton("💾 导出结果")
        self.btn_export.setObjectName("btnExport")
        self.btn_export.clicked.connect(self.on_export_result)
        self.btn_export.setEnabled(False)
        control_layout.addWidget(self.btn_export)

        # 清空按钮
        self.btn_clear = QPushButton("🗑 清空结果")
        self.btn_clear.clicked.connect(self.on_clear)
        control_layout.addWidget(self.btn_clear)

        layout.addWidget(control_group)

        # 检测设置
        settings_group = QGroupBox("检测设置")
        settings_layout = QGridLayout(settings_group)
        settings_layout.setSpacing(5)

        # 置信度阈值
        settings_layout.addWidget(QLabel("置信度阈值:"), 0, 0)
        self.conf_spin = QSpinBox()
        self.conf_spin.setRange(1, 99)
        self.conf_spin.setValue(25)
        self.conf_spin.setSuffix("%")
        self.conf_spin.valueChanged.connect(self._update_conf_threshold)
        settings_layout.addWidget(self.conf_spin, 0, 1)

        # IoU 阈值
        settings_layout.addWidget(QLabel("IoU 阈值:"), 1, 0)
        self.iou_spin = QSpinBox()
        self.iou_spin.setRange(1, 99)
        self.iou_spin.setValue(45)
        self.iou_spin.setSuffix("%")
        self.iou_spin.valueChanged.connect(self._update_iou_threshold)
        settings_layout.addWidget(self.iou_spin, 1, 1)

        layout.addWidget(settings_group)

        # 状态信息
        status_group = QGroupBox("运行状态")
        status_layout = QVBoxLayout(status_group)
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(150)
        self.status_text.setPlaceholderText("系统运行状态将显示在这里...")
        status_layout.addWidget(self.status_text)
        layout.addWidget(status_group)

        # 弹性空间
        layout.addStretch()

        return panel

    def _create_right_panel(self) -> QWidget:
        """创建右侧显示面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # 图像显示区域
        display_group = QGroupBox("检测结果显示")
        display_layout = QVBoxLayout(display_group)

        # 图像显示标签
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(640, 480)
        self.image_label.setStyleSheet(
            "border: 2px dashed #cccccc; border-radius: 5px; background-color: #2c2c2c;"
        )
        self.image_label.setText("请上传图片或开启摄像头进行检测")
        self.image_label.setFont(QFont("Arial", 14))
        self.image_label.setStyleSheet(
            "border: 2px dashed #cccccc; border-radius: 5px; "
            "background-color: #2c2c2c; color: white;"
        )

        # 放入滚动区域
        scroll = QScrollArea()
        scroll.setWidget(self.image_label)
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(500)
        display_layout.addWidget(scroll)

        layout.addWidget(display_group)

        # 检测结果列表
        result_group = QGroupBox("检测结果详情")
        result_layout = QVBoxLayout(result_group)

        # 结果表格
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(4)
        self.result_table.setHorizontalHeaderLabels(["类别", "置信度", "边界框", "数量"])
        self.result_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.result_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.result_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.result_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.result_table.setAlternatingRowColors(True)
        self.result_table.setMaximumHeight(200)

        result_layout.addWidget(self.result_table)

        # 统计信息
        self.stats_label = QLabel("等待检测...")
        self.stats_label.setStyleSheet("color: #555555; font-size: 12px; padding: 5px;")
        result_layout.addWidget(self.stats_label)

        layout.addWidget(result_group)

        return panel

    # ==================== 事件处理 ====================

    def _update_conf_threshold(self, value: int):
        """更新置信度阈值"""
        if self.detector:
            self.detector.cfg.CONF_THRESHOLD = value / 100.0

    def _update_iou_threshold(self, value: int):
        """更新 IoU 阈值"""
        if self.detector:
            self.detector.cfg.IOU_THRESHOLD = value / 100.0

    def on_upload_image(self):
        """上传图片"""
        if self.detector is None:
            QMessageBox.warning(self, "警告", "模型未加载，请先检查模型文件")
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片",
            "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp);;所有文件 (*.*)"
        )

        if not file_path:
            return

        # 读取并显示图片
        img = cv2.imread(file_path)
        if img is None:
            QMessageBox.warning(self, "错误", "无法读取图片文件")
            return

        self.current_image = img
        self.current_source = ("image", file_path)

        # 显示图片
        self._display_image(img)

        self.btn_detect.setEnabled(True)
        self.add_status(f"已加载图片: {os.path.basename(file_path)}")

    def on_upload_video(self):
        """上传视频"""
        if self.detector is None:
            QMessageBox.warning(self, "警告", "模型未加载，请先检查模型文件")
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*.*)"
        )

        if not file_path:
            return

        self.current_source = ("video", file_path)
        self.btn_detect.setEnabled(True)
        self.add_status(f"已加载视频: {os.path.basename(file_path)}")

    def on_toggle_camera(self):
        """切换摄像头检测"""
        if self.detector is None:
            QMessageBox.warning(self, "警告", "模型未加载，请先检查模型文件")
            return

        if self.is_camera_running:
            # 停止摄像头
            self._stop_detection_thread()
            self.btn_camera.setText("📷 摄像头检测")
            self.btn_camera.setStyleSheet("")
            self.is_camera_running = False
            self.btn_detect.setEnabled(True)
        else:
            # 启动摄像头
            self.current_source = ("camera", 0)
            self._start_detection_thread("camera", 0)
            self.btn_camera.setText("⏹ 关闭摄像头")
            self.btn_camera.setStyleSheet("background-color: #e74c3c;")
            self.is_camera_running = True
            self.btn_detect.setEnabled(False)

    def on_start_detection(self):
        """开始检测"""
        if not hasattr(self, "current_source"):
            QMessageBox.warning(self, "提示", "请先上传图片或视频")
            return

        source_type, source_data = self.current_source

        if source_type == "image":
            # 图片检测在主线程中同步进行
            self._detect_image(source_data)
        elif source_type == "video":
            # 视频检测在子线程中进行
            self._start_detection_thread("video", source_data)
            self.btn_detect.setEnabled(False)

    def on_stop_detection(self):
        """停止检测"""
        self._stop_detection_thread()
        self.btn_detect.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.add_status("检测已停止")

    def on_export_result(self):
        """导出结果图片"""
        if self.current_image is None:
            QMessageBox.warning(self, "提示", "没有可导出的结果")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存结果图片",
            "detection_result.jpg",
            "图片文件 (*.jpg *.png *.bmp);;所有文件 (*.*)"
        )

        if not file_path:
            return

        # 保存绘制了检测结果的图片
        result_img = self.detector.draw_detections(
            self.current_image, self.current_detections
        )
        cv2.imwrite(file_path, result_img)
        self.add_status(f"结果已导出: {file_path}")

    def on_clear(self):
        """清空结果"""
        self.current_image = None
        self.current_detections = []
        self.image_label.clear()
        self.image_label.setText("请上传图片或开启摄像头进行检测")
        self.image_label.setStyleSheet(
            "border: 2px dashed #cccccc; border-radius: 5px; "
            "background-color: #2c2c2c; color: white;"
        )
        self.result_table.setRowCount(0)
        self.stats_label.setText("等待检测...")
        self.btn_detect.setEnabled(False)
        self.btn_export.setEnabled(False)
        self.add_status("已清空所有结果")

    # ==================== 检测功能 ====================

    def _detect_image(self, image_path: str):
        """检测单张图片"""
        self.add_status("正在检测图片...")

        img = cv2.imread(image_path)
        if img is None:
            self.add_status("错误: 无法读取图片")
            return

        self.current_image = img

        # 执行检测
        detections = self.detector.get_detection_result(img)
        self.current_detections = detections

        # 绘制结果
        result_img = self.detector.draw_detections(img, detections)
        self._display_image(result_img)

        # 更新结果表格
        self._update_results_table(detections)

        self.btn_export.setEnabled(True)
        self.add_status(f"检测完成! 检测到 {len(detections)} 个目标")

    def _start_detection_thread(self, source_type: str, source_data):
        """启动检测线程"""
        if self.detection_thread and self.detection_thread.isRunning():
            self._stop_detection_thread()

        self.detection_thread = DetectionThread(
            self.detector, source_type, source_data
        )
        self.detection_thread.update_image.connect(self._on_update_image)
        self.detection_thread.update_results.connect(self._on_update_results)
        self.detection_thread.update_status.connect(self.add_status)
        self.detection_thread.finished.connect(self._on_detection_finished)
        self.detection_thread.start()

        self.btn_stop.setEnabled(True)
        self.add_status("检测线程已启动")

    def _stop_detection_thread(self):
        """停止检测线程"""
        if self.detection_thread and self.detection_thread.isRunning():
            self.detection_thread.stop()
            self.detection_thread.wait(2000)
            self.detection_thread = None

        self.is_video_running = False
        self.btn_stop.setEnabled(False)

    def _on_update_image(self, img: np.ndarray):
        """更新显示的图像"""
        self.current_image = img
        self._display_image(img)

    def _on_update_results(self, detections: list):
        """更新检测结果"""
        self.current_detections = detections
        self._update_results_table(detections)
        self.btn_export.setEnabled(len(detections) > 0)

    def _on_detection_finished(self):
        """检测线程完成"""
        self.btn_stop.setEnabled(False)
        if not self.is_camera_running:
            self.btn_detect.setEnabled(True)

    # ==================== 辅助功能 ====================

    def _display_image(self, img: np.ndarray):
        """在标签中显示图像"""
        if img is None:
            return

        # 获取标签尺寸
        label_size = self.image_label.size()
        label_w = label_size.width()
        label_h = label_size.height()

        if label_w <= 0 or label_h <= 0:
            label_w, label_h = 640, 480

        # 调整图像尺寸适应标签
        h, w = img.shape[:2]
        scale = min(label_w / w, label_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)

        resized = cv2.resize(img, (new_w, new_h))

        # 转换为 QImage
        if len(resized.shape) == 3:
            rgb_image = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qimage = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        else:
            qimage = QImage(resized.data, new_w, new_h, QImage.Format_Grayscale8)

        # 设置到标签
        pixmap = QPixmap.fromImage(qimage)
        self.image_label.setPixmap(pixmap)
        self.image_label.setStyleSheet("border: 2px solid #4a90d9; border-radius: 5px;")

    def _update_results_table(self, detections: list):
        """更新结果表格"""
        self.result_table.setRowCount(0)

        # 统计各类别数量
        class_counts = {}
        for det in detections:
            cls_name = det["class_name"]
            if cls_name not in class_counts:
                class_counts[cls_name] = {
                    "detections": [],
                    "count": 0,
                }
            class_counts[cls_name]["detections"].append(det)
            class_counts[cls_name]["count"] += 1

        # 填充表格
        row = 0
        for cls_name, data in class_counts.items():
            for i, det in enumerate(data["detections"]):
                self.result_table.insertRow(row)

                # 类别
                item_class = QTableWidgetItem(cls_name)
                item_class.setTextAlignment(Qt.AlignCenter)
                self.result_table.setItem(row, 0, item_class)

                # 置信度
                if i == 0:
                    item_conf = QTableWidgetItem(f"{det['confidence']:.3f}")
                else:
                    item_conf = QTableWidgetItem(f"{det['confidence']:.3f}")
                item_conf.setTextAlignment(Qt.AlignCenter)
                self.result_table.setItem(row, 1, item_conf)

                # 边界框
                bbox = det["bbox"]
                item_bbox = QTableWidgetItem(
                    f"({int(bbox[0])}, {int(bbox[1])}, {int(bbox[2])}, {int(bbox[3])})"
                )
                self.result_table.setItem(row, 2, item_bbox)

                # 数量（只在第一行显示）
                if i == 0:
                    item_count = QTableWidgetItem(str(data["count"]))
                    item_count.setTextAlignment(Qt.AlignCenter)
                    self.result_table.setItem(row, 3, item_count)

                row += 1

        # 更新统计信息
        total = len(detections)
        if total > 0:
            classes_str = ", ".join([f"{k}: {v['count']}" for k, v in class_counts.items()])
            self.stats_label.setText(f"总计: {total} 个目标 | {classes_str}")
        else:
            self.stats_label.setText("未检测到目标")

    def add_status(self, message: str):
        """添加状态信息"""
        timestamp = time.strftime("%H:%M:%S")
        self.status_text.append(f"[{timestamp}] {message}")
        # 滚动到底部
        scrollbar = self.status_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


# ==================== 主入口 ====================

def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 设置应用图标
    app.setWindowIcon(QIcon())

    # 创建主窗口
    window = MainWindow()
    window.show()

    # 运行应用
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()