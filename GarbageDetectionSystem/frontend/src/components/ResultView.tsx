/**
 * ResultView - 检测结果图像显示
 *
 * 在图片上绘制 YOLO 检测框（不同类别不同颜色）
 */

import { useEffect, useRef } from "react";
import { motion } from "framer-motion";
import type { Detection } from "@/types";
import { CLASS_COLORS, CLASS_NAMES_CN } from "@/types";

interface Props {
  imageDataUrl: string;
  detections: Detection[];
  imageWidth: number;
  imageHeight: number;
  inferenceTime: number | null;
}

export default function ResultView({
  imageDataUrl,
  detections,
  imageWidth,
  imageHeight,
  inferenceTime,
}: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !imageDataUrl) return;

    const img = new Image();
    img.onload = () => {
      const maxW = canvas.parentElement?.clientWidth ?? 640;
      const scale = Math.min(maxW / img.width, 600 / img.height, 1);
      const w = img.width * scale;
      const h = img.height * scale;

      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext("2d")!;

      // 绘制原图
      ctx.drawImage(img, 0, 0, w, h);

      // 绘制检测框
      detections.forEach((det) => {
        const [x1, y1, x2, y2] = det.bbox.map((v) => v * scale);
        const color = CLASS_COLORS[det.class_name] || "#ffffff";

        // 边界框
        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);

        // 标签背景
        const cn = CLASS_NAMES_CN[det.class_name] || det.class_name;
        const label = `${cn} ${(det.confidence * 100).toFixed(0)}%`;
        ctx.font = "bold 14px system-ui, sans-serif";
        const tw = ctx.measureText(label).width;
        ctx.fillStyle = color;
        ctx.fillRect(x1, y1 - 28, tw + 12, 28);

        // 标签文字
        ctx.fillStyle = "#000";
        ctx.fillText(label, x1 + 6, y1 - 8);
      });
    };
    img.src = imageDataUrl;
  }, [imageDataUrl, detections]);

  return (
    <motion.div
      className="overflow-hidden rounded-xl border border-zinc-700/50 bg-zinc-900"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4 }}
    >
      {/* 顶部栏 */}
      <div className="flex items-center justify-between border-b border-zinc-800 px-4 py-2">
        <span className="text-xs font-medium text-zinc-400">检测结果</span>
        <div className="flex items-center gap-3 text-xs text-zinc-500">
          {inferenceTime !== null && (
            <span>
              推理耗时: <span className="text-emerald-400">{inferenceTime.toFixed(1)}ms</span>
            </span>
          )}
          <span>
            目标数: <span className="text-amber-400">{detections.length}</span>
          </span>
        </div>
      </div>

      {/* 画布 */}
      <div className="flex items-center justify-center bg-zinc-950 p-2">
        <canvas
          ref={canvasRef}
          className="max-w-full rounded-lg"
          style={{ maxHeight: "600px" }}
        />
      </div>
    </motion.div>
  );
}