/**
 * HistoryPanel - 检测历史记录
 *
 * 展示浏览器 LocalStorage 中存储的最近检测记录
 */

import { motion, AnimatePresence } from "framer-motion";
import { Clock, Trash2 } from "lucide-react";
import type { HistoryItem } from "@/types";
import { CLASS_NAMES_CN } from "@/types";

interface Props {
  history: HistoryItem[];
  onSelect: (item: HistoryItem) => void;
  onClear: () => void;
}

export default function HistoryPanel({ history, onSelect, onClear }: Props) {
  if (history.length === 0) {
    return (
      <div className="rounded-xl border border-zinc-700/50 bg-zinc-900 p-6 text-center">
        <Clock className="mx-auto mb-2 h-8 w-8 text-zinc-600" />
        <p className="text-xs text-zinc-500">暂无检测历史</p>
      </div>
    );
  }

  return (
    <motion.div
      className="rounded-xl border border-zinc-700/50 bg-zinc-900"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.4 }}
    >
      {/* 标题栏 */}
      <div className="flex items-center justify-between border-b border-zinc-800 px-4 py-2">
        <span className="text-xs font-medium text-zinc-400">
          检测历史 ({history.length})
        </span>
        <button
          onClick={onClear}
          className="flex items-center gap-1 rounded-lg px-2 py-1 text-xs text-zinc-500 transition-colors hover:bg-zinc-800 hover:text-red-400"
        >
          <Trash2 className="h-3 w-3" />
          清空
        </button>
      </div>

      {/* 历史列表 */}
      <div className="max-h-[280px] space-y-1 overflow-y-auto p-2">
        <AnimatePresence>
          {history.map((item) => {
            const total = item.detections.length;
            const topClass = item.detections[0]?.class_name;
            const topCN = CLASS_NAMES_CN[topClass || ""] || topClass || "";
            return (
              <motion.button
                key={item.id}
                className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left transition-colors hover:bg-zinc-800/50"
                onClick={() => onSelect(item)}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3 }}
                whileHover={{ x: 4 }}
              >
                {/* 缩略图 */}
                <img
                  src={item.thumbnail}
                  alt={item.filename}
                  className="h-10 w-10 flex-shrink-0 rounded-lg object-cover"
                />

                {/* 信息 */}
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium text-zinc-300">
                    {item.filename}
                  </p>
                  <p className="text-xs text-zinc-500">
                    {total} 个目标 · {topCN}
                    {item.detections.length > 1 ? " 等" : ""}
                  </p>
                </div>

                {/* 时间 */}
                <span className="flex-shrink-0 text-xs text-zinc-600">
                  {new Date(item.timestamp).toLocaleTimeString("zh-CN", {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </motion.button>
            );
          })}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}