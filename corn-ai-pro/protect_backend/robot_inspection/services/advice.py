"""通过 Ollama 生成农业诊断建议。"""
import requests

from ..config import OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_URL


def get_ai_advice(class_name, confidence):
    prompt = f"""你是一名玉米种植与植物病理学专家。巡检 YOLO 检测到：{class_name}，置信度 {float(confidence or 0):.0%}。
请用简洁中文分为“病害分析”和“防治建议”两部分，说明典型症状与诱因、风险评估、农业防治措施及用药建议。用药请提醒遵照产品标签和当地农技指导。"""
    try:
        response = requests.post(f"{OLLAMA_URL}/api/chat", json={
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": "你是玉米种植与植物病理学专家，回答专业、简洁、可落地。"},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "options": {"temperature": 0.4, "num_predict": 1200},
        }, timeout=OLLAMA_TIMEOUT)
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except requests.exceptions.ConnectionError:
        return f"无法连接 Ollama（{OLLAMA_URL}），请启动 Ollama 并准备模型 {OLLAMA_MODEL}。"
    except requests.exceptions.Timeout:
        return f"Ollama 请求超时（{OLLAMA_TIMEOUT}s），请稍后重试。"
    except Exception as exc:
        return f"AI 诊断失败：{exc}"
