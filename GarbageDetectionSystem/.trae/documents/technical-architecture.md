## 1. 架构设计

```mermaid
flowchart TD
    subgraph Frontend["前端（React + Vite）"]
        UI["用户界面组件"]
        API["API 通信层"]
        State["状态管理"]
    end
    
    subgraph Backend["后端（FastAPI）"]
        Route["路由层"]
        Detect["检测服务"]
        Model["YOLOv8 模型"]
    end
    
    subgraph Storage["存储"]
        FS["文件系统<br/>上传临时存储"]
        Local["浏览器 LocalStorage<br/>检测历史"]
    end
    
    UI --> API
    API --> Route
    Route --> Detect
    Detect --> Model
    API --> Local
    Route --> FS
```

## 2. 技术选型

| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| 前端框架 | React | 18.x | SPA 单页应用 |
| 构建工具 | Vite | 5.x | 快速开发服务器和构建 |
| 样式 | Tailwind CSS | 3.x | 原子化 CSS |
| 图表 | Chart.js + react-chartjs-2 | 最新 | 统计图展示 |
| 动画 | Framer Motion | 11.x | 页面交互动画 |
| 后端框架 | FastAPI | 0.110+ | 异步 Python Web 框架 |
| 模型推理 | Ultralytics YOLO | 8.x | YOLOv8 模型加载与推理 |
| 图片处理 | Pillow / OpenCV | 最新 | 图片预处理 |
| 服务器 | Uvicorn | 最新 | ASGI 服务器 |

## 3. 路由定义

### 前端路由（SPA 单页）
| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | 检测页面 | 主页面，包含上传、检测、结果展示所有功能 |

### 后端 API 路由
| 路由 | 方法 | 说明 |
|------|------|------|
| `/api/detect` | POST | 上传图片并执行检测，返回检测结果 |
| `/api/health` | GET | 健康检查接口 |

## 4. API 定义

### POST /api/detect
上传图片进行垃圾分类检测

**请求：**
- Content-Type: `multipart/form-data`
- Body: `file` - 图片文件（JPG/PNG/BMP，最大 10MB）

**响应 200：**
```json
{
  "success": true,
  "detections": [
    {
      "class_id": 0,
      "class_name": "cardboard",
      "confidence": 0.95,
      "bbox": [100, 50, 300, 400]
    }
  ],
  "class_counts": {
    "cardboard": 1,
    "plastic": 2
  },
  "image_width": 640,
  "image_height": 640,
  "inference_time_ms": 45.2
}
```

**响应 400：**
```json
{
  "success": false,
  "error": "无效的图片文件"
}
```

### GET /api/health
**响应 200：**
```json
{
  "status": "ok",
  "model_loaded": true,
  "gpu_available": true,
  "classes": ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
}
```

## 5. 后端架构

```mermaid
flowchart TD
    subgraph FastAPI["FastAPI 应用"]
        CORS["CORS 中间件"]
        Router["API 路由"]
        Val["请求验证"]
    end
    
    subgraph Service["检测服务层"]
        ModelSrv["ModelService"]
        Preproc["图片预处理"]
        Infer["模型推理"]
        Postproc["结果解析"]
    end
    
    subgraph Model["模型"]
        YOLO["YOLOv8 + CBAM<br/>best.pt"]
    end
    
    Client["浏览器客户端"] --> CORS
    CORS --> Router
    Router --> Val
    Val --> ModelSrv
    ModelSrv --> Preproc
    Preproc --> Infer
    Infer --> Postproc
    Postproc --> Router
    Router --> Client
    
    Infer --> YOLO
```

## 6. 数据模型

### 6.1 图片上传临时存储
上传的图片保存在 `results/uploads/` 目录，检测完成后保留 1 小时自动清理。

### 6.2 检测历史（浏览器 LocalStorage）
```json
{
  "history": [
    {
      "id": "uuid",
      "timestamp": "2026-06-06T12:00:00",
      "filename": "example.jpg",
      "thumbnail": "data:image/...",
      "detections": [...],
      "class_counts": {...}
    }
  ]
}
```