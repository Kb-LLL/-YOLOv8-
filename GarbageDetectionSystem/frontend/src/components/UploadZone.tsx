/**
 * UploadZone - 图片拖拽上传区域
 *
 * 支持点击选择和拖拽上传，文件类型限制为图片格式
 */

import { useCallback, useRef, useState } from "react";
import { motion } from "framer-motion";
import { Upload, ImageIcon } from "lucide-react";

interface Props {
  onFileSelected: (file: File) => void;
  disabled?: boolean;
}

export default function UploadZone({ onFileSelected, disabled }: Props) {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(
    (file: File) => {
      if (!file.type.startsWith("image/")) return;
      if (file.size > 10 * 1024 * 1024) {
        alert("图片大小不能超过 10MB");
        return;
      }
      onFileSelected(file);
    },
    [onFileSelected],
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleFile(file);
      e.target.value = "";
    },
    [handleFile],
  );

  return (
    <motion.div
      className={`relative cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition-colors ${
        isDragging
          ? "border-emerald-400 bg-emerald-500/10"
          : "border-zinc-600 bg-zinc-800/40 hover:border-zinc-500 hover:bg-zinc-800/60"
      } ${disabled ? "pointer-events-none opacity-50" : ""}`}
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      whileHover={{ scale: disabled ? 1 : 1.01 }}
      whileTap={{ scale: disabled ? 1 : 0.99 }}
    >
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={handleChange}
      />

      {/* 上传图标 */}
      <motion.div
        className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-500/10"
        animate={isDragging ? { scale: 1.15, backgroundColor: "rgba(16,185,129,0.2)" } : {}}
      >
        {isDragging ? (
          <ImageIcon className="h-8 w-8 text-emerald-400" />
        ) : (
          <Upload className="h-8 w-8 text-zinc-400" />
        )}
      </motion.div>

      <p className="text-base font-medium text-zinc-300">
        {isDragging ? "松开以上传图片" : "拖拽图片到此处，或点击上传"}
      </p>
      <p className="mt-1 text-xs text-zinc-500">
        支持 JPG、PNG、BMP 格式，最大 10MB
      </p>
    </motion.div>
  );
}