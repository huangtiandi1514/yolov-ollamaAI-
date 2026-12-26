# -*- coding: utf-8 -*-
"""玉米病害知识库（静态数据，国赛展示用）。"""
from ..errors import NotFoundError

# 字段：id/name/category/icon/symptoms/cause/condition/prevent/drugs/tips
KNOWLEDGE = [
    {
        "id": 1, "name": "玉米大斑病", "category": "叶部病害", "icon": "🍂",
        "symptoms": "叶片出现长梭形、灰褐色大斑，边缘水渍状，严重时病斑连片导致整叶枯死。",
        "cause": "由大斑病凸脐蠕孢菌侵染引起，属真菌性病害。",
        "condition": "温度 20~28℃、湿度高或多雾天气发病重；连作、密度过大、偏施氮肥易诱发。",
        "prevent": "选用抗病品种；合理轮作；及时清除病残体；加强田间通风降湿；发病初期用药防治。",
        "drugs": "戊唑醇、苯醚甲环唑、吡唑醚菌酯、代森锰锌",
        "tips": "大喇叭口期至抽雄期是防治关键窗口，雨后及时补喷。",
    },
    {
        "id": 2, "name": "玉米小斑病", "category": "叶部病害", "icon": "🍃",
        "symptoms": "叶片出现小而多、边缘红褐色、中央灰褐色的椭圆形病斑，潮湿时生灰黑色霉层。",
        "cause": "由玉蜀黍平脐蠕孢菌侵染引起，属真菌性病害。",
        "condition": "高温高湿（25~30℃）条件下流行；田间郁闭、氮肥过量发病重。",
        "prevent": "种植抗病品种；合理密植；增施磷钾肥；及时排水降湿；发病初期用药。",
        "drugs": "百菌清、代森锰锌、丙环唑、苯醚甲环唑",
        "tips": "小斑病发病快，发现中心病株应立即挑治并全田预防。",
    },
    {
        "id": 3, "name": "玉米锈病", "category": "叶部病害", "icon": "🌾",
        "symptoms": "叶片正反面散生或聚生黄褐色夏孢子堆，破裂后散出铁锈色粉末，后期形成黑色冬孢子堆。",
        "cause": "由玉米柄锈菌侵染引起，靠气流远距离传播的真菌性病害。",
        "condition": "气温 16~23℃、湿度大时流行；南方冬繁区菌源多、偏施氮肥发病重。",
        "prevent": "选用抗锈品种；避免偏施氮肥；发病初期用药保护。",
        "drugs": "三唑酮、戊唑醇、氟环唑、嘧菌酯",
        "tips": "锈病传播快，全田见病率达 5% 即应全面用药。",
    },
    {
        "id": 4, "name": "玉米茎腐病", "category": "茎部病害", "icon": "🌱",
        "symptoms": "茎基部出现水渍状褐色病斑，组织软腐、髓部变色中空，植株易倒伏，穗位以下茎秆干枯。",
        "cause": "多由禾谷镰孢菌等复合侵染，属土传真菌性病害。",
        "condition": "灌浆期遇高温高湿、雨后骤晴发病重；土壤板结、连作地块高发。",
        "prevent": "选用抗病品种；种子包衣；合理轮作；增施钾肥；及时排水；收获后清除病株。",
        "drugs": "恶霉灵、噻呋酰胺、咯菌腈（拌种/灌根）",
        "tips": "茎腐病重在预防，播种期拌种是最经济有效的措施。",
    },
    {
        "id": 5, "name": "玉米纹枯病", "category": "茎部病害", "icon": "🌿",
        "symptoms": "近地面叶鞘先出现水渍状灰绿色病斑，后呈云纹状大斑，严重时包裹茎秆致倒伏。",
        "cause": "由立枯丝核菌侵染引起，属土传真菌性病害。",
        "condition": "高温高湿、种植密度大、偏施氮肥时发生重。",
        "prevent": "合理密植；降低田间湿度；发病初期剥除病叶鞘；药剂挑治。",
        "drugs": "井冈霉素、噻呋酰胺、苯醚甲环唑·丙环唑",
        "tips": "剥除基部病叶鞘可显著延缓病情扩展。",
    },
    {
        "id": 6, "name": "玉米黑粉病", "category": "穗部病害", "icon": "🖤",
        "symptoms": "茎秆、叶鞘、雄穗和果穗上形成瘤状物，外被白色薄膜，成熟后破裂散出大量黑色粉末。",
        "cause": "由玉蜀黍黑粉菌侵染引起，属真菌性病害。",
        "condition": "高温干旱与降雨交替、虫伤或机械损伤多时发病重。",
        "prevent": "选用抗病品种；种子处理；避免田间操作造成伤口；及时摘除病瘤并深埋。",
        "drugs": "三唑酮、福美双（拌种）",
        "tips": "病瘤成熟前摘除并带出田外深埋，可大幅减少来年菌源。",
    },
    {
        "id": 7, "name": "玉米蚜虫", "category": "虫害", "icon": "🐛",
        "symptoms": "成、若蚜群集于心叶、叶背和雄穗吸汁为害，分泌蜜露引发煤污病，叶片卷曲、植株矮缩。",
        "cause": "玉米蚜（禾谷缢管蚜等）暴发，温暖干燥气候利于繁殖。",
        "condition": "抽雄期前后高温少雨、天敌少时蚜量激增。",
        "prevent": "保护利用瓢虫等天敌；合理灌溉；发生初期挑治，控制中心蚜株。",
        "drugs": "吡虫啉、噻虫嗪、啶虫脒、氟啶虫胺腈",
        "tips": "蚜虫传播玉米矮花叶病毒，防蚜也是防病毒病的关键。",
    },
    {
        "id": 8, "name": "玉米螟（玉米钻心虫）", "category": "虫害", "icon": "🐞",
        "symptoms": "幼虫蛀食心叶、茎秆和雌穗，形成排孔状蛀道，茎秆易折断，穗部籽粒被蛀食。",
        "cause": "亚洲玉米螟为害，属鳞翅目螟蛾科。",
        "condition": "春玉米心叶期、夏玉米穗期为主要为害期，越冬虫源基数大时重发。",
        "prevent": "越冬期处理秸秆杀灭虫源；心叶末期颗粒剂灌心；释放赤眼蜂生物防治；成虫期灯诱。",
        "drugs": "氯虫苯甲酰胺、甲维盐、苏云金杆菌（Bt）、杀虫单",
        "tips": "心叶末期是药剂防治的最佳窗口，错过将显著降低防效。",
    },
]


def list_all(category: str = "", keyword: str = ""):
    """按分类/关键词筛选知识条目。"""
    items = KNOWLEDGE
    if category:
        items = [i for i in items if i["category"] == category]
    if keyword:
        kw = keyword.strip()
        items = [i for i in items if kw in i["name"] or kw in i["symptoms"] or kw in i["drugs"]]
    return items


def get_detail(kid: int):
    for item in KNOWLEDGE:
        if item["id"] == kid:
            return item
    raise NotFoundError("未找到该病害知识条目")


def categories():
    cats = []
    for item in KNOWLEDGE:
        if item["category"] not in cats:
            cats.append(item["category"])
    return cats
