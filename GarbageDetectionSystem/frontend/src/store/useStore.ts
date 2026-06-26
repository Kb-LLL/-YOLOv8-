/**
 * 全局状态管理 - Zustand Store
 *
 * 管理检测结果、历史记录、加载状态等全局数据
 */

import { create } from "zustand";
import type { Detection, ClassCounts, HistoryItem } from "@/types";

interface AppState {
  // ---- 检测结果 ----
  /** 原始图片的 data URL */
  imageDataUrl: string | null;
  /** 检测结果列表 */
  detections: Detection[];
  /** 类别统计 */
  classCounts: ClassCounts;
  /** 推理耗时（ms） */
  inferenceTime: number | null;
  /** 是否正在检测 */
  isDetecting: boolean;
  /** 错误信息 */
  error: string | null;

  // ---- 检测历史 ----
  /** 历史记录列表 */
  history: HistoryItem[];

  // ---- 当前模式 ----
  /** 当前模式: upload | camera | result */
  mode: "upload" | "camera" | "result";

  // ---- Actions ----
  setImageDataUrl: (url: string | null) => void;
  setDetections: (detections: Detection[]) => void;
  setClassCounts: (counts: ClassCounts) => void;
  setInferenceTime: (time: number | null) => void;
  setIsDetecting: (v: boolean) => void;
  setError: (err: string | null) => void;
  setMode: (mode: "upload" | "camera" | "result") => void;
  addHistoryItem: (item: HistoryItem) => void;
  setHistory: (history: HistoryItem[]) => void;
  clearResults: () => void;
  /** 从 LocalStorage 恢复历史记录 */
  loadHistory: () => void;
}

export const useStore = create<AppState>((set, get) => ({
  imageDataUrl: null,
  detections: [],
  classCounts: {},
  inferenceTime: null,
  isDetecting: false,
  error: null,
  history: [],
  mode: "upload",

  setImageDataUrl: (url) => set({ imageDataUrl: url }),
  setDetections: (detections) => set({ detections }),
  setClassCounts: (counts) => set({ classCounts: counts }),
  setInferenceTime: (time) => set({ inferenceTime: time }),
  setIsDetecting: (v) => set({ isDetecting: v }),
  setError: (err) => set({ error: err }),
  setMode: (mode) => set({ mode }),

  addHistoryItem: (item) => {
    const { history } = get();
    const updated = [item, ...history].slice(0, 20);
    set({ history: updated });
    try {
      localStorage.setItem("detection_history", JSON.stringify(updated));
    } catch {
      // 存储满时静默忽略
    }
  },

  setHistory: (history) => set({ history }),

  clearResults: () =>
    set({
      imageDataUrl: null,
      detections: [],
      classCounts: {},
      inferenceTime: null,
      error: null,
      mode: "upload",
    }),

  loadHistory: () => {
    try {
      const raw = localStorage.getItem("detection_history");
      if (raw) {
        const history: HistoryItem[] = JSON.parse(raw);
        set({ history });
      }
    } catch {
      // ignore
    }
  },
}));