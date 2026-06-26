/**
 * StatsPanel - 检测统计面板
 *
 * 展示各类别检测数量统计，使用 Chart.js 饼图和柱状图
 */

import { useEffect, useRef } from "react";
import { motion } from "framer-motion";
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from "chart.js";
import { Pie, Bar } from "react-chartjs-2";
import type { ClassCounts } from "@/types";
import { COLORS } from "@/types";

// 注册 Chart.js 组件
ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

interface Props {
  classCounts: ClassCounts;
}

const LABELS = ["cardboard", "glass", "metal", "paper", "plastic", "trash"];

export default function StatsPanel({ classCounts }: Props) {
  const hasData = Object.keys(classCounts).length > 0;
  if (!hasData) return null;

  const labels = LABELS.filter((l) => (classCounts[l] ?? 0) > 0);
  const data = labels.map((l) => classCounts[l] ?? 0);
  const colors = labels.map((l) => COLORS[LABELS.indexOf(l)] ?? "#666");

  const pieData = {
    labels,
    datasets: [
      {
        data,
        backgroundColor: colors.map((c) => c + "CC"),
        borderColor: colors,
        borderWidth: 2,
      },
    ],
  };

  const barData = {
    labels,
    datasets: [
      {
        label: "数量",
        data,
        backgroundColor: colors.map((c) => c + "AA"),
        borderColor: colors,
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

  const pieOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: "bottom" as const,
        labels: { color: "#a1a1aa", padding: 12, font: { size: 11 } },
      },
    },
  };

  const barOptions = {
    responsive: true,
    indexAxis: "y" as const,
    plugins: {
      legend: { display: false },
    },
    scales: {
      x: {
        ticks: { color: "#a1a1aa", stepSize: 1 },
        grid: { color: "#27272a" },
      },
      y: {
        ticks: { color: "#a1a1aa", font: { size: 11 } },
        grid: { display: false },
      },
    },
  };

  return (
    <motion.div
      className="rounded-xl border border-zinc-700/50 bg-zinc-900 p-4"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.3 }}
    >
      <h3 className="mb-3 text-xs font-medium text-zinc-400">数量统计</h3>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="flex items-center justify-center">
          <div className="w-full max-w-[200px]">
            <Pie data={pieData} options={pieOptions} />
          </div>
        </div>
        <div className="flex items-center">
          <div className="w-full">
            <Bar data={barData} options={barOptions} />
          </div>
        </div>
      </div>
    </motion.div>
  );
}