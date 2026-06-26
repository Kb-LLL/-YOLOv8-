/** 检测结果中的单个目标 */
export interface Detection {
  class_id: number;
  class_name: string;
  confidence: number;
  bbox: [number, number, number, number];
}

/** 各类别数量统计 */
export interface ClassCounts {
  [className: string]: number;
}

/** 后端检测 API 响应 */
export interface DetectResponse {
  success: boolean;
  detections: Detection[];
  class_counts: ClassCounts;
  image_width: number;
  image_height: number;
  inference_time_ms: number;
  error?: string;
}

/** 后端健康检查响应 */
export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  gpu_available: boolean;
  classes: string[];
}

/** 检测历史记录 */
export interface HistoryItem {
  id: string;
  timestamp: string;
  filename: string;
  thumbnail: string;
  detections: Detection[];
  class_counts: ClassCounts;
}

/** 类别颜色映射 */
export const CLASS_COLORS: Record<string, string> = {
  cardboard: "#ef4444",
  glass: "#22c55e",
  metal: "#3b82f6",
  paper: "#eab308",
  plastic: "#a855f7",
  trash: "#06b6d4",
};

/** 类别中文名称映射 */
export const CLASS_NAMES_CN: Record<string, string> = {
  cardboard: "纸板",
  glass: "玻璃",
  metal: "金属",
  paper: "纸张",
  plastic: "塑料",
  trash: "其他垃圾",
};

/** 6 个类别的标准颜色列表 */
export const COLORS: string[] = [
  "#ef4444", "#22c55e", "#3b82f6",
  "#eab308", "#a855f7", "#06b6d4",
];