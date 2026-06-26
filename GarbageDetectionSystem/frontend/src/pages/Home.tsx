/**
 * Home - 垃圾分类检测系统主页面
 *
 * 整合所有子组件，管理检测流程：
 * 上传/拍照 → 发送到后端 → 展示结果
 */

import { useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Loader2, Upload, AlertCircle } from "lucide-react";

import { useStore } from "@/store/useStore";
import { detectImage } from "@/services/api";
import type { HistoryItem } from "@/types";

import HeroSection from "@/components/HeroSection";
import UploadZone from "@/components/UploadZone";
import CameraCapture from "@/components/CameraCapture";
import ResultView from "@/components/ResultView";
import ResultList from "@/components/ResultList";
import StatsPanel from "@/components/StatsPanel";
import HistoryPanel from "@/components/HistoryPanel";

export default function Home() {
  const {
    imageDataUrl,
    detections,
    classCounts,
    inferenceTime,
    isDetecting,
    error,
    history,
    mode,
    setImageDataUrl,
    setDetections,
    setClassCounts,
    setInferenceTime,
    setIsDetecting,
    setError,
    setMode,
    addHistoryItem,
    clearResults,
    loadHistory,
  } = useStore();

  // 初始化加载历史记录
  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  /** 统一处理检测结果 */
  const handleDetection = useCallback(
    async (file: File, thumbnail: string) => {
      setIsDetecting(true);
      setError(null);
      setMode("result");

      try {
        const res = await detectImage(file);
        if (!res.success) {
          setError(res.error || "检测失败");
          setMode("upload");
          return;
        }

        setDetections(res.detections);
        setClassCounts(res.class_counts);
        setInferenceTime(res.inference_time_ms);

        // 添加到历史
        const historyItem: HistoryItem = {
          id: crypto.randomUUID(),
          timestamp: new Date().toISOString(),
          filename: file.name,
          thumbnail,
          detections: res.detections,
          class_counts: res.class_counts,
        };
        addHistoryItem(historyItem);
      } catch (err: any) {
        setError(err.message || "网络请求失败，请确保后端服务已启动");
        setMode("upload");
        setImageDataUrl(null);
      } finally {
        setIsDetecting(false);
      }
    },
    [setIsDetecting, setError, setMode, setDetections, setClassCounts, setInferenceTime, addHistoryItem, setImageDataUrl],
  );

  /** 上传文件回调 */
  const handleFileSelected = useCallback(
    (file: File) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const url = e.target?.result as string;
        setImageDataUrl(url);
        handleDetection(file, url);
      };
      reader.readAsDataURL(file);
    },
    [setImageDataUrl, handleDetection],
  );

  /** 摄像头拍照回调 */
  const handleCameraCapture = useCallback(
    (blob: Blob) => {
      const file = new File([blob], `camera_${Date.now()}.jpg`, { type: "image/jpeg" });
      const reader = new FileReader();
      reader.onload = (e) => {
        const url = e.target?.result as string;
        setImageDataUrl(url);
        handleDetection(file, url);
      };
      reader.readAsDataURL(file);
    },
    [setImageDataUrl, handleDetection],
  );

  /** 从历史记录加载 */
  const handleHistorySelect = useCallback(
    (item: HistoryItem) => {
      setImageDataUrl(item.thumbnail);
      setDetections(item.detections);
      setClassCounts(item.class_counts);
      setMode("result");
    },
    [setImageDataUrl, setDetections, setClassCounts, setMode],
  );

  /** 回到上传模式 */
  const handleBackToUpload = useCallback(() => {
    clearResults();
  }, [clearResults]);

  const showResult = mode === "result" && imageDataUrl;

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      {/* Hero 区域 */}
      <HeroSection />

      {/* 主内容区 */}
      <main className="mx-auto max-w-6xl px-4 pb-16">
        {/* 模式切换：上传 / 结果 */}
        <AnimatePresence mode="wait">
          {!showResult ? (
            /* ---- 上传模式 ---- */
            <motion.div
              key="upload"
              className="mx-auto max-w-2xl space-y-6"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* 上传区 */}
              <UploadZone onFileSelected={handleFileSelected} disabled={isDetecting} />

              {/* 分隔 */}
              <div className="flex items-center gap-3">
                <div className="h-px flex-1 bg-zinc-800" />
                <span className="text-xs text-zinc-600">或者</span>
                <div className="h-px flex-1 bg-zinc-800" />
              </div>

              {/* 摄像头 */}
              <CameraCapture onCapture={handleCameraCapture} disabled={isDetecting} />

              {/* 加载状态 */}
              {isDetecting && (
                <motion.div
                  className="flex items-center justify-center gap-3 rounded-xl bg-zinc-900 py-4"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                >
                  <Loader2 className="h-5 w-5 animate-spin text-emerald-400" />
                  <span className="text-sm text-zinc-400">正在进行模型推理...</span>
                </motion.div>
              )}

              {/* 错误提示 */}
              <AnimatePresence>
                {error && (
                  <motion.div
                    className="flex items-start gap-3 rounded-xl border border-red-800/50 bg-red-900/20 p-4"
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                  >
                    <AlertCircle className="mt-0.5 h-5 w-5 flex-shrink-0 text-red-400" />
                    <div className="text-sm text-red-300">{error}</div>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* 历史记录 */}
              <HistoryPanel
                history={history}
                onSelect={handleHistorySelect}
                onClear={() => {
                  useStore.getState().setHistory([]);
                  localStorage.removeItem("detection_history");
                }}
              />
            </motion.div>
          ) : (
            /* ---- 结果模式 ---- */
            <motion.div
              key="result"
              className="space-y-6"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* 顶部操作栏 */}
              <div className="flex items-center justify-between">
                <button
                  onClick={handleBackToUpload}
                  className="flex items-center gap-2 rounded-xl bg-zinc-800 px-4 py-2 text-sm text-zinc-300 transition-colors hover:bg-zinc-700"
                >
                  <Upload className="h-4 w-4" />
                  重新上传
                </button>
              </div>

              {/* 结果展示 */}
              <ResultView
                imageDataUrl={imageDataUrl}
                detections={detections}
                imageWidth={640}
                imageHeight={640}
                inferenceTime={inferenceTime}
              />

              {/* 详情 + 统计 */}
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <ResultList detections={detections} />
                <StatsPanel classCounts={classCounts} />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* 页脚 */}
      <footer className="border-t border-zinc-800 px-4 py-6 text-center text-xs text-zinc-600">
        基于 YOLOv8 + CBAM 的垃圾分类智能检测系统 &copy; {new Date().getFullYear()}
      </footer>
    </div>
  );
}