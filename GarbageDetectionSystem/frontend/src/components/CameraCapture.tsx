import { useRef, useState, useCallback, useEffect } from "react";
import { motion } from "framer-motion";
import { Camera, StopCircle } from "lucide-react";

interface Props {
  onCapture: (blob: Blob) => void;
  disabled?: boolean;
}

export default function CameraCapture({ onCapture, disabled }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [isActive, setIsActive] = useState(false);
  const [flash, setFlash] = useState(false);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
        streamRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (isActive && streamRef.current && videoRef.current) {
      const video = videoRef.current;
      video.srcObject = streamRef.current;
      video.onloadedmetadata = () => {
        video.play().catch(() => {});
      };
      video.play().catch(() => {});
    }
  }, [isActive]);

  const startCamera = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      });

      streamRef.current = stream;
      setIsActive(true);
    } catch (err: any) {
      let msg = "";
      if (err.name === "NotAllowedError") {
        msg = "摄像头权限被拒绝，请在浏览器地址栏左侧的锁图标中允许访问";
      } else if (err.name === "NotFoundError") {
        msg = "未检测到摄像头设备";
      } else if (err.name === "NotReadableError") {
        msg = "摄像头被其他程序占用，请关闭使用摄像头的应用";
      } else {
        msg = `摄像头启动失败: ${err.message || "未知错误"}`;
      }
      alert(msg);
    }
  }, []);

  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    setIsActive(false);
  }, []);

  const capture = useCallback(() => {
    const video = videoRef.current;
    if (!video || !isActive) return;

    setFlash(true);
    setTimeout(() => setFlash(false), 200);

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.drawImage(video, 0, 0);

    canvas.toBlob((blob) => {
      if (blob) onCapture(blob);
    }, "image/jpeg", 0.92);
  }, [onCapture, isActive]);

  return (
    <motion.div
      className="overflow-hidden rounded-xl border border-zinc-700/50 bg-zinc-900"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <div className="border-b border-zinc-800 px-4 py-2">
        <span className="text-xs font-medium text-zinc-400">摄像头拍照</span>
      </div>

      <div className="relative flex items-center justify-center bg-black p-2">
        {!isActive ? (
          <div className="flex h-64 w-full items-center justify-center">
            <button
              onClick={startCamera}
              disabled={disabled}
              className="flex items-center gap-2 rounded-xl bg-emerald-600 px-6 py-3 text-sm font-medium text-white transition-all hover:bg-emerald-500 disabled:opacity-50"
            >
              <Camera className="h-5 w-5" />
              开启摄像头
            </button>
          </div>
        ) : (
          <>
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="max-h-[480px] w-full rounded-lg bg-black object-contain"
            />

            {flash && (
              <div className="pointer-events-none absolute inset-0 animate-pulse rounded-lg bg-white/60" />
            )}

            <div className="absolute bottom-4 left-1/2 flex -translate-x-1/2 gap-3">
              <button
                onClick={capture}
                disabled={disabled}
                className="flex items-center gap-2 rounded-full bg-emerald-600 px-5 py-2.5 text-sm font-medium text-white shadow-lg transition-all hover:bg-emerald-500 disabled:opacity-50"
              >
                <Camera className="h-4 w-4" />
                拍照检测
              </button>
              <button
                onClick={stopCamera}
                className="flex items-center gap-2 rounded-full bg-red-600/80 px-4 py-2.5 text-sm text-white transition-all hover:bg-red-500"
              >
                <StopCircle className="h-4 w-4" />
                关闭
              </button>
            </div>
          </>
        )}
      </div>
    </motion.div>
  );
}