/** API 服务 - 封装与后端的 HTTP 通信 */

import type { DetectResponse, HealthResponse } from "@/types";

/** 后端 API 基地址 */
const API_BASE = "http://localhost:8000";

/**
 * 上传图片进行垃圾分类检测
 * @param file - 图片文件
 * @returns 检测结果
 */
export async function detectImage(file: File): Promise<DetectResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/api/detect`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: "请求失败" }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }

  return res.json();
}

/**
 * 健康检查
 * @returns 后端状态
 */
export async function healthCheck(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/health`);
  if (!res.ok) throw new Error("后端服务不可用");
  return res.json();
}