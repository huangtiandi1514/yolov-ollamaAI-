# -*- coding: utf-8 -*-
"""Ollama 大模型服务：健康检查、对话问答、诊断报告、导航文案润色。"""
import logging
import threading

import requests

from config import Config

logger = logging.getLogger("corn.service.llm")


class LLMService:
    """封装本地 Ollama 服务的对话能力。"""

    def __init__(self):
        self.available = False
        self._lock = threading.Lock()
        self._health_checked = False

    # ---------- 健康检查 ----------
    def check_health(self, force: bool = False) -> bool:
        """检查 Ollama 是否可用；结果缓存，避免每次请求都探测。"""
        if self._health_checked and not force:
            return self.available
        self._health_checked = True
        try:
            resp = requests.get(Config.OLLAMA_TAGS_API, timeout=5)
            if resp.status_code != 200:
                self.available = False
                return False
            models = [m.get("name") for m in resp.json().get("models", [])]
            if Config.OLLAMA_MODEL not in models:
                logger.warning("Ollama 中未找到模型 %s，请执行：ollama pull %s",
                               Config.OLLAMA_MODEL, Config.OLLAMA_MODEL)
                self.available = False
                return False
            self.available = True
            return True
        except requests.exceptions.ConnectionError:
            self.available = False
            return False
        except Exception as exc:  # noqa: BLE001
            logger.warning("Ollama 健康检查失败：%s", exc)
            self.available = False
            return False

    # ---------- 对话 ----------
    def chat(self, messages, temperature=0.6, num_predict=1000):
        """发送对话消息，返回 (回复文本, 错误信息)。"""
        if not self.available:
            return None, "Ollama 服务未启动，AI 功能不可用"
        payload = {
            "model": Config.OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature, "num_predict": num_predict},
        }
        with self._lock:  # 本地小模型并发能力有限，串行化请求
            try:
                resp = requests.post(Config.OLLAMA_API, json=payload, timeout=Config.OLLAMA_TIMEOUT)
                data = resp.json()
                if "error" in data:
                    return None, f"大模型返回错误：{data['error']}"
                return data["message"]["content"], None
            except requests.exceptions.ConnectionError:
                self.available = False
                return None, "无法连接 Ollama 服务，请检查 Ollama 是否启动"
            except requests.exceptions.Timeout:
                return None, "大模型请求超时，请稍后重试"
            except Exception as exc:  # noqa: BLE001
                logger.exception("Ollama 对话失败")
                return None, f"AI 生成失败：{exc}"

    def qa(self, user_input: str, history=None):
        """AI 问答接口。history 为 [{role, content}]。"""
        messages = [
            {
                "role": "system",
                "content": "你是玉米病害农业专家，用户可咨询玉米种植、各类病害识别、防治、"
                "田间管理问题，回答简洁专业。",
            }
        ]
        messages.extend(history or [])
        messages.append({"role": "user", "content": user_input})
        reply, err = self.chat(messages, temperature=0.6, num_predict=1000)
        return reply, err

    def generate_diagnosis(self, detect_text: str):
        """根据检测结果生成完整诊断报告。"""
        system_prompt = (
            "你是国家级玉米种植与植物病理学专家，精通玉米各类病害识别、成因分析、"
            "危害评估、防治方案。必须根据检测结果给出专业可落地诊断报告。"
        )
        user_prompt = (
            f"玉米病害检测结果如下：\n{detect_text}\n\n"
            "生成完整诊断报告，包含：病害确诊、发生程度、发病诱因、产量危害、全套防治方案。"
        )
        return self.chat([{"role": "system", "content": system_prompt},
                          {"role": "user", "content": user_prompt}],
                         temperature=0.5, num_predict=1500)

    def polish_navigation(self, raw_steps: list):
        """将导航指令润色为口语化文案，失败时原样返回。"""
        if not raw_steps or not self.available:
            return raw_steps
        system_prompt = (
            "优化导航指令为简洁易懂的口语化表达，保留路名和转向，每条控制在30字内。"
            "只输出优化后的步骤，不要其他内容。"
        )
        user_prompt = "\n".join(
            [f"{i + 1}. {s['instruction']}" for i, s in enumerate(raw_steps)]
        )
        content, err = self.chat(
            [{"role": "system", "content": system_prompt},
             {"role": "user", "content": user_prompt}],
            temperature=0.4, num_predict=800,
        )
        if err or not content:
            return raw_steps
        import re as _re

        lines = [s.strip() for s in content.split("\n") if s.strip()]
        if len(lines) >= len(raw_steps) // 2:
            for i, line in enumerate(lines[: len(raw_steps)]):
                raw_steps[i]["instruction"] = _re.sub(r"^\d+[.、]\s*", "", line)
        return raw_steps
