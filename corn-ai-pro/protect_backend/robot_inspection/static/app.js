/* ==================================================================
   农业智能巡检机器人 · 前端控制逻辑
   功能：状态轮询 / 检测结果渲染 / AI 诊断 / 巡检记录
================================================================== */

"use strict";

const ROBOT_API = "/api/robot";

// ---------------- 工具函数 ----------------
async function fetchJSON(url, options) {
  const resp = await fetch(url, options);
  if (!resp.ok) throw new Error("HTTP " + resp.status);
  return resp.json();
}

function esc(s) {
  const div = document.createElement("div");
  div.textContent = s == null ? "" : String(s);
  return div.innerHTML;
}

// ---------------- 元素引用 ----------------
const el = {
  badgeCamera: document.getElementById("badge-camera"),
  badgeModel:  document.getElementById("badge-model"),
  badgeDevice: document.getElementById("badge-device"),
  badgeRes:    document.getElementById("badge-res"),
  badgeFps:    document.getElementById("badge-fps"),
  detCount:    document.getElementById("det-count"),
  results:     document.getElementById("results"),
  corner:      document.getElementById("corner-info"),
  advice:      document.getElementById("advice"),
  recordMsg:   document.getElementById("record-msg"),
  recordsBody: document.querySelector("#records tbody"),
};

// 保存最近一次检测结果，供 AI 诊断 / 巡检记录使用
let latestDetections = [];
let latestTime = "";

// ---------------- 1. 系统状态轮询 ----------------
async function refreshStatus() {
  try {
    const s = await fetchJSON(ROBOT_API + "/status");

    // 相机状态
    el.badgeCamera.textContent = "📷 相机: " + (s.camera === "online" ? "在线" : "离线");
    el.badgeCamera.className = "badge " + (s.camera === "online" ? "on" : "off");

    // 模型状态
    el.badgeModel.textContent = "🧠 模型: " + (s.model === "loaded" ? "已加载" : "未加载");
    el.badgeModel.className = "badge " + (s.model === "loaded" ? "on" : "off");

    // 设备 / 分辨率 / FPS
    el.badgeDevice.textContent = "⚡ 设备: " + (s.device === "0" ? "CUDA GPU" : "CPU");
    el.badgeRes.textContent = "🖥 分辨率: " + (s.resolution && s.resolution[0] ? s.resolution.join("x") : "--");
    el.badgeFps.textContent = "🎞 FPS: " + (s.fps || 0).toFixed(1);
  } catch (e) {
    el.badgeCamera.textContent = "📷 相机: 连接失败";
    el.badgeCamera.className = "badge off";
  }
}

// ---------------- 2. 最新检测结果轮询 ----------------
async function refreshLatest() {
  try {
    const d = await fetchJSON(ROBOT_API + "/latest");
    latestDetections = d.detections || [];
    latestTime = d.time || "";
    el.detCount.textContent = d.count + " 个目标";
    el.badgeFps.textContent = "🎞 FPS: " + (d.fps || 0).toFixed(1);
    el.corner.textContent = "最近检测: " + (latestTime || "--");

    renderResults(latestDetections);
  } catch (e) { /* 服务器暂不可达，忽略 */ }
}

// 渲染检测结果列表
function renderResults(dets) {
  if (!dets.length) {
    el.results.innerHTML = '<li class="empty">暂无检测结果</li>';
    return;
  }
  el.results.innerHTML = dets.map(d => {
    const pct = Math.round((d.confidence || 0) * 100);
    return `<li>
      <span class="cls">🌽 ${esc(d.class)}</span>
      <span class="conf-bar"><i style="width:${pct}%"></i></span>
      <span class="conf">${pct}%</span>
    </li>`;
  }).join("");
}

// ---------------- 3. AI 农业诊断建议 ----------------
async function getAIAdvice() {
  if (!latestDetections.length) {
    el.advice.innerHTML = '<p class="hint">当前没有检测到病害目标，请先确认摄像头画面中有玉米叶片。</p>';
    return;
  }
  // 取置信度最高的目标
  const top = latestDetections.reduce((a, b) =>
    (b.confidence || 0) > (a.confidence || 0) ? b : a);
  el.advice.innerHTML = '<p class="loading">⏳ 正在请求本地大模型(qwen2.5:3b)生成诊断建议，请稍候...</p>';
  try {
    const r = await fetchJSON(ROBOT_API + "/ai_advice", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ class_name: top.class, confidence: top.confidence }),
    });
    // 将模型输出按 "病害分析 / 防治建议" 简单分段高亮
    const txt = esc(r.advice || "");
    const html = txt
      .replace(/\*\*/g, "")
      .replace(/^(病害分析|防治建议)[：:]/m, '<h3>$1：</h3>');
    el.advice.innerHTML = html || '<p class="hint">模型未返回内容。</p>';
  } catch (e) {
    el.advice.innerHTML = '<p class="hint">请求失败：' + esc(e.message) + '</p>';
  }
}

// ---------------- 4. 巡检记录 ----------------
async function refreshRecords() {
  try {
    const r = await fetchJSON(ROBOT_API + "/records");
    renderRecords(r.records || []);
  } catch (e) { /* 忽略 */ }
}

function renderRecords(records) {
  if (!records.length) {
    el.recordsBody.innerHTML = '<tr><td colspan="6" class="empty">暂无记录，点击「记录本次巡检」保存</td></tr>';
    return;
  }
  el.recordsBody.innerHTML = records.map(rec => {
    const pct = Math.round((rec.confidence || 0) * 100);
    const advice = (rec.advice || "").replace(/\*\*/g, "").slice(0, 120);
    return `<tr>
      <td>${esc(rec.inspection_no)}</td>
      <td>${esc(rec.detect_time)}</td>
      <td>🌽 ${esc(rec.class_name)}</td>
      <td>${pct}%</td>
      <td>${rec.image_path ? `<img class="thumb" src="${ROBOT_API}/record_image/${esc(rec.image_path.split("/").pop())}">` : "--"}</td>
      <td class="advice-cell">${advice ? esc(advice) + "…" : "--"}</td>
    </tr>`;
  }).join("");
}

async function recordInspection() {
  el.recordMsg.className = "toast";
  el.recordMsg.textContent = "⏳ 正在保存巡检记录...";
  try {
    // 附带最新 AI 建议（若已生成）
    const adviceText = el.advice.textContent.replace("点击按钮，将当前最高置信度检测结果发送给本地大模型，生成「病害分析 + 防治建议」。", "");
    const r = await fetchJSON(ROBOT_API + "/record", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ advice: adviceText.trim().slice(0, 2000) }),
    });
    if (r.success) {
      el.recordMsg.className = "toast ok";
      el.recordMsg.textContent = `✅ 已记录巡检 ${r.inspection_no}（${r.class}）`;
      refreshRecords();
    } else {
      el.recordMsg.className = "toast err";
      el.recordMsg.textContent = "❌ " + (r.error || "记录失败");
    }
  } catch (e) {
    el.recordMsg.className = "toast err";
    el.recordMsg.textContent = "❌ " + e.message;
  }
}

// ---------------- 5. 事件绑定与启动 ----------------
document.getElementById("btn-advice").addEventListener("click", getAIAdvice);
document.getElementById("btn-record").addEventListener("click", recordInspection);
document.getElementById("btn-refresh").addEventListener("click", refreshRecords);

// 页面加载后立即执行一次，并定时轮询
refreshStatus();
refreshLatest();
refreshRecords();
setInterval(refreshStatus, 2000);   // 每 2 秒刷新状态
setInterval(refreshLatest, 1500);   // 每 1.5 秒刷新检测结果
