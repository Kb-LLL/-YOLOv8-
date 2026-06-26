/**
 * HeroSection - 页面顶部品牌展示区域
 *
 * 包含标题、副标题和装饰性背景动效
 */

import { motion } from "framer-motion";
import { Recycle, Sparkles } from "lucide-react";

export default function HeroSection() {
  return (
    <section className="relative overflow-hidden px-6 pt-16 pb-8 text-center">
      {/* 背景光晕 */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute left-1/2 top-0 h-[500px] w-[500px] -translate-x-1/2 rounded-full bg-emerald-500/10 blur-[120px]" />
        <div className="absolute left-1/4 top-40 h-[300px] w-[300px] rounded-full bg-amber-500/5 blur-[100px]" />
        <div className="absolute right-1/4 top-60 h-[250px] w-[250px] rounded-full bg-cyan-500/5 blur-[90px]" />
      </div>

      {/* 浮动装饰图标 */}
      <motion.div
        className="pointer-events-none absolute left-[15%] top-10 text-emerald-400/20"
        animate={{ y: [0, -15, 0], rotate: [0, 10, 0] }}
        transition={{ duration: 5, repeat: Infinity, ease: "easeInOut" }}
      >
        <Recycle size={48} />
      </motion.div>
      <motion.div
        className="pointer-events-none absolute right-[18%] top-20 text-amber-400/15"
        animate={{ y: [0, 12, 0], rotate: [0, -8, 0] }}
        transition={{ duration: 4.5, repeat: Infinity, ease: "easeInOut", delay: 1 }}
      >
        <Sparkles size={36} />
      </motion.div>

      {/* 标题 */}
      <motion.h1
        className="bg-gradient-to-r from-emerald-300 via-green-200 to-amber-300 bg-clip-text text-4xl font-bold tracking-tight text-transparent sm:text-5xl md:text-6xl"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
      >
        垃圾分类智能检测
      </motion.h1>

      {/* 副标题 */}
      <motion.p
        className="mx-auto mt-4 max-w-2xl text-base text-zinc-400 sm:text-lg"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.2, ease: "easeOut" }}
      >
        基于 YOLOv8 + CBAM 深度学习模型，实时识别
        <span className="mx-1 inline-block rounded-full bg-emerald-500/20 px-3 py-0.5 text-emerald-300">
          6 类生活垃圾
        </span>
        ，让垃圾分类更智能高效
      </motion.p>

      {/* 类别标签 */}
      <motion.div
        className="mt-6 flex flex-wrap justify-center gap-2"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.6, delay: 0.5 }}
      >
        {[
          { label: "纸板", color: "border-red-500/40 text-red-300" },
          { label: "玻璃", color: "border-green-500/40 text-green-300" },
          { label: "金属", color: "border-blue-500/40 text-blue-300" },
          { label: "纸张", color: "border-yellow-500/40 text-yellow-300" },
          { label: "塑料", color: "border-purple-500/40 text-purple-300" },
          { label: "其他", color: "border-cyan-500/40 text-cyan-300" },
        ].map((item) => (
          <span
            key={item.label}
            className={`rounded-full border px-3 py-0.5 text-xs font-medium ${item.color} bg-white/5 backdrop-blur-sm`}
          >
            {item.label}
          </span>
        ))}
      </motion.div>
    </section>
  );
}