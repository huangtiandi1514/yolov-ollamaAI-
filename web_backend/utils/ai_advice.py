# -*- coding: utf-8 -*-
"""AI 农业诊断建议：优先本地 Ollama(qwen2.5:3b)，不可用时回退内置专家知识库"""

import requests

OLLAMA_URL = 'http://127.0.0.1:11434'
OLLAMA_MODEL = 'qwen2.5:3b'
OLLAMA_TIMEOUT = 45

# 内置专家知识库（Ollama 不可用时的兜底诊断）
FALLBACK_KNOWLEDGE = {
    '玉米灰斑病': """🌱 病害确诊：玉米灰斑病（Cercospora Leaf Spot），典型症状为叶片上出现灰白色至浅褐色矩形病斑，病斑沿叶脉扩展，潮湿时表面生灰色霉层，严重时叶片枯死。

📊 发生程度：{level}（检出 {count} 处病斑）。

🔍 发病诱因：高温高湿、田间郁闭通风不良、连作重茬、氮肥偏多植株柔嫩、品种感病。

⚠️ 产量危害：灰斑病破坏叶片光合面积，影响灌浆，一般减产 10%-30%，重发田块可达 50% 以上。

🛡️ 全套防治：
1. 农业防治：选用抗病品种；合理密植、改善通风透光；增施磷钾肥、控氮；收获后清除病残体并深翻。
2. 化学防治：发病初期喷施 75% 百菌清可湿性粉剂 600-800 倍液，或 50% 多菌灵 500 倍液、25% 丙环唑乳油 2000 倍液，间隔 7-10 天连喷 2-3 次。
3. 田间管理：及时中耕除草、排涝降湿，避免田间长期高湿。""",

    '玉米锈病': """🌱 病害确诊：玉米锈病（Common Rust），典型症状为叶片正反面出现铁锈色圆形或椭圆形粉状孢子堆，后期孢子堆变黑，严重时叶片枯黄。

📊 发生程度：{level}（检出 {count} 处病斑）。

🔍 发病诱因：夏季高温多雨、田间湿度大、偏施氮肥、品种抗性差、病残体带菌越冬。

⚠️ 产量危害：锈病消耗植株养分、破坏光合作用，导致籽粒秕瘦，一般减产 10%-20%，重发年份减产可达 40%。

🛡️ 全套防治：
1. 农业防治：选用抗锈品种；合理密植；增施磷钾肥增强抗性；收获后彻底清园。
2. 化学防治：发病初期喷施 25% 三唑酮可湿性粉剂 1500 倍液，或 43% 戊唑醇悬浮剂 3000 倍液、12.5% 烯唑醇 2500 倍液，间隔 10 天连喷 2 次。
3. 田间管理：雨后及时排水降湿，避免大水漫灌，保持田间通风。""",

    '玉米大斑病': """🌱 病害确诊：玉米大斑病（Northern Leaf Blight），典型症状为叶片出现长梭形大斑，中央灰褐色、边缘水渍状，潮湿时病斑表面生黑色霉层，严重时叶片枯死。

📊 发生程度：{level}（检出 {count} 处病斑）。

🔍 发病诱因：多雨高湿、气温 20-25℃ 最适流行、连作、氮肥过量、播种密度过大。

⚠️ 产量危害：大斑病是玉米主要叶部病害，破坏光合作用，影响雌穗发育与灌浆，一般减产 15%-30%，严重田块减产 50% 以上。

🛡️ 全套防治：
1. 农业防治：选用抗大斑病品种；合理轮作；平衡施肥；收获后深翻灭茬。
2. 化学防治：发病初期喷施 75% 百菌清 600 倍液，或 50% 苯菌灵 1500 倍液、10% 苯醚甲环唑 1500 倍液，间隔 7-10 天连喷 2-3 次。
3. 田间管理：加强中耕培土、改善田间小气候，雨后及时排涝。""",

    '健康': """🌱 病害确诊：未检测到明显玉米病害，植株叶片状态健康。

📊 发生程度：正常（未检出病害目标）。

🔍 发病诱因：无需处理，当前长势良好。

⚠️ 产量危害：无，继续保持科学管理可获稳产。

🛡️ 后续建议：
1. 保持合理水肥管理，追施拔节肥与穗肥。
2. 定期巡田，关注天气预报，雨后重点观察叶部有无异常。
3. 预防为主，可在大喇叭口期喷施保护性杀菌剂并防治玉米螟。""",
}


def _fallback_report(summary_text, level, risk, counts):
    """根据检出类别生成内置知识库报告"""
    parts = []
    if counts:
        for name, cnt in counts.items():
            tpl = FALLBACK_KNOWLEDGE.get(name)
            if tpl:
                parts.append(tpl.format(level=level, count=cnt))
    if not parts:
        parts.append(FALLBACK_KNOWLEDGE['健康'])
    head = '📊 检测摘要：\n%s\n🚨 病害等级：%s\n📈 风险指数：%d/100\n\n' % (summary_text, level, risk)
    return head + '\n\n'.join(parts)


def ask_ollama(messages):
    """调用本地 Ollama，失败返回 None"""
    payload = {
        'model': OLLAMA_MODEL,
        'messages': messages,
        'stream': False,
        'options': {'temperature': 0.4, 'num_predict': 1200},
    }
    try:
        resp = requests.post(OLLAMA_URL + '/api/chat', json=payload, timeout=OLLAMA_TIMEOUT)
        resp.raise_for_status()
        return resp.json()['message']['content'].strip()
    except Exception:
        return None


def get_diagnosis(summary_text, counts, level, risk):
    """生成 AI 诊断报告：优先 Ollama，失败回退知识库"""
    system = {'role': 'system',
              'content': '你是国家级玉米种植与植物病理学专家，精通玉米各类病害识别、成因分析、危害评估、防治方案。必须根据检测病害类型、数量给出专业可落地诊断报告。'}
    prompt = ('玉米病害检测结果如下：\n%s\n\n生成【玉米病害专业诊断报告】，必须包含5部分：\n'
              '1. 🌱 病害确诊：病害名称、典型识别症状\n'
              '2. 📊 发生程度：轻度/中度/重度判定依据\n'
              '3. 🔍 发病诱因：气候、田间管理、病原菌传播\n'
              '4. ⚠️ 产量危害：对生长、籽粒产量、品质影响\n'
              '5. 🛡️ 全套防治：农业防治+化学药剂+日常田间管理（具体药剂名称、用量、周期）') % summary_text
    ollama_text = ask_ollama([system, {'role': 'user', 'content': prompt}])
    if ollama_text:
        return '📊 检测摘要：\n%s\n🚨 病害等级：%s\n📈 风险指数：%d/100\n\n===== AI 专家诊断报告 =====\n\n%s' % (
            summary_text, level, risk, ollama_text)
    return _fallback_report(summary_text, level, risk, counts)
