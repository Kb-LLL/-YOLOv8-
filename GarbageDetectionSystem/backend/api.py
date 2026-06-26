"""
FastAPI 后端服务 - YOLOv8 垃圾分类检测 API

提供模型推理的 RESTful API，供前端 Web 页面调用。

启动方式:
    python api.py
    # 或
    uvicorn api:app --host 0.0.0.0 --port 8000 --reload
"""

import os
import sys
import uuid
import time
import shutil
from pathlib import Path

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


# ==================== 配置 ====================

# 模型权重路径
WEIGHTS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "weights", "best.pt"
)

# 类别名称
CLASSES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]

# 上传临时目录
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ==================== 模型加载 ====================

model = None

def load_model():
    """尝试加载 YOLOv8 模型"""
    global model
    if os.path.exists(WEIGHTS_PATH):
        try:
            from ultralytics import YOLO
            model = YOLO(WEIGHTS_PATH)
            print(f"✅ 模型加载成功: {WEIGHTS_PATH}")
            return True
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            return False
    else:
        print(f"⚠️ 模型文件不存在: {WEIGHTS_PATH}")
        print("请先运行 train.py 训练模型")
        return False


# ==================== FastAPI 应用 ====================

app = FastAPI(
    title="垃圾分类检测 API",
    description="基于 YOLOv8 + CBAM 的垃圾分类智能检测系统后端接口",
    version="1.0.0",
)

# CORS 配置 - 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发阶段允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== API 路由 ====================

@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "gpu_available": False,  # 会在模型加载后更新
        "classes": CLASSES,
    }


@app.post("/api/detect")
async def detect(file: UploadFile = File(...)):
    """
    垃圾分类检测接口

    接收上传的图片，执行 YOLOv8 推理，返回检测结果。

    参数:
        file: 图片文件 (JPG/PNG/BMP)

    返回:
        {
            "success": bool,
            "detections": [...],
            "class_counts": {...},
            "inference_time_ms": float,
            "image_width": int,
            "image_height": int
        }
    """
    # 1. 检查模型是否已加载
    if model is None:
        loaded = load_model()
        if not loaded:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "error": "模型未加载，请先训练模型 (python train.py)",
                }
            )

    # 2. 验证文件类型
    if not file.content_type or not file.content_type.startswith("image/"):
        return JSONResponse(
            status_code=400,
            content={"success": False, "error": "仅支持图片文件"},
        )

    # 3. 保存上传文件
    file_ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    save_filename = f"{uuid.uuid4().hex}{file_ext}"
    save_path = os.path.join(UPLOAD_DIR, save_filename)

    try:
        contents = await file.read()
        with open(save_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

    # 4. 模型推理
    try:
        start_time = time.time()

        results = model(
            save_path,
            conf=0.25,
            iou=0.45,
            imgsz=640,
            verbose=False,
        )

        inference_time = (time.time() - start_time) * 1000  # 转为 ms

        # 5. 解析结果
        detections = []
        class_counts = {name: 0 for name in CLASSES}

        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            confs = results[0].boxes.conf.cpu().numpy()
            cls_ids = results[0].boxes.cls.cpu().numpy().astype(int)

            img_h, img_w = results[0].orig_shape if hasattr(results[0], 'orig_shape') else (0, 0)

            for i in range(len(boxes)):
                class_id = int(cls_ids[i])
                class_name = CLASSES[class_id] if class_id < len(CLASSES) else "unknown"
                confidence = float(confs[i])
                bbox = boxes[i].tolist()

                detections.append({
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": round(confidence, 4),
                    "bbox": [round(v, 1) for v in bbox],
                })

                if class_name in class_counts:
                    class_counts[class_name] += 1

        # 6. 清理上传文件
        try:
            os.remove(save_path)
        except:
            pass

        # 获取图像尺寸
        if len(results) > 0:
            orig_shape = results[0].orig_shape if hasattr(results[0], 'orig_shape') else (640, 640)
            img_h, img_w = orig_shape
        else:
            img_w, img_h = 640, 640

        return {
            "success": True,
            "detections": detections,
            "class_counts": {k: v for k, v in class_counts.items() if v > 0},
            "image_width": img_w,
            "image_height": img_h,
            "inference_time_ms": round(inference_time, 2),
        }

    except Exception as e:
        # 清理文件
        try:
            os.remove(save_path)
        except:
            pass

        return JSONResponse(
            status_code=500,
            content={"success": False, "error": f"推理失败: {str(e)}"},
        )


# ==================== 启动入口 ====================

if __name__ == "__main__":
    import uvicorn

    # 启动时尝试加载模型
    load_model()

    print("\n" + "=" * 50)
    print("  🚀 垃圾分类检测 API 服务启动")
    print(f"  📡 地址: http://localhost:8000")
    print(f"  📋 API 文档: http://localhost:8000/docs")
    print(f"  🧠 模型状态: {'已加载' if model else '未加载'}")
    print("=" * 50 + "\n")

    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )