/**
 * ResultList - 检测结果详情列表
 *
 * 表格形式展示每个检测到的目标：类别、置信度、边界框坐标
 */

import { motion } from "framer-motion";
import type { Detection } from "@/types";
import { CLASS_COLORS, CLASS_NAMES_CN } from "@/types";

interface Props {
  detections: Detection[];
}

export default function ResultList({ detections }: Props) {
  if (detections.length === 0) return null;

  return (
    <motion.div
      className="overflow-hidden rounded-xl border border-zinc-700/50 bg-zinc-900"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.2 }}
    >
      <div className="border-b border-zinc-800 px-4 py-2">
        <span className="text-xs font-medium text-zinc-400">检测详情</span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-zinc-800 text-xs text-zinc-500">
              <th className="px-4 py-2 text-left font-medium">类别</th>
              <th className="px-4 py-2 text-left font-medium">中文名称</th>
              <th className="px-4 py-2 text-right font-medium">置信度</th>
              <th className="px-4 py-2 text-right font-medium">边界框</th>
            </tr>
          </thead>
          <tbody>
            {detections.map((det, i) => {
              const color = CLASS_COLORS[det.class_name] || "#fff";
              const cn = CLASS_NAMES_CN[det.class_name] || det.class_name;
              return (
                <motion.tr
                  key={i}
                  className="border-b border-zinc-800/50 transition-colors hover:bg-zinc-800/30"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.05 }}
                >
                  <td className="px-4 py-2.5">
                    <div className="flex items-center gap-2">
                      <span
                        className="h-2.5 w-2.5 rounded-full"
                        style={{ backgroundColor: color }}
                      />
                      <span className="font-medium text-zinc-200">{det.class_name}</span>
                    </div>
                  </td>
                  <td className="px-4 py-2.5 text-zinc-400">{cn}</td>
                  <td className="px-4 py-2.5 text-right font-mono text-emerald-400">
                    {(det.confidence * 100).toFixed(1)}%
                  </td>
                  <td className="px-4 py-2.5 text-right font-mono text-xs text-zinc-500">
                    [{det.bbox.map((v) => v.toFixed(0)).join(", ")}]
                  </td>
                </motion.tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
}