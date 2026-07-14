"""
五音配伍算法模块
基于五行生克规则+SPA态势度，为每个SPA结果生成个性化音乐处方
"""
from typing import Dict, List, Optional
from .spa_engine import DIMENSION_TUNES, DIMENSION_NAMES, DIMENSION_ELEMENTS, DIMENSION_ORGANS


# 复合证型配伍方案 (主音, 辅音, 主权重, 辅权重)
COMPOSITE_PRESCRIPTIONS = {
    "木郁土壅": {
        "main_tune": "角", "main_track": "鹧鸪飞",
        "aux_tune": "宫", "aux_track": "春江花月夜",
        "main_weight": 0.7, "aux_weight": 0.3,
        "logic": "先疏肝泻火、疏解躁怒，再健脾止思、破除内耗"
    },
    "土金郁滞": {
        "main_tune": "宫", "main_track": "平沙落雁",
        "aux_tune": "商", "aux_track": "白雪",
        "main_weight": 0.7, "aux_weight": 0.3,
        "logic": "健脾宁神、终止思虑反刍，宣肺开郁、提振消沉心境"
    },
    "金水不宁": {
        "main_tune": "商", "main_track": "将军令",
        "aux_tune": "羽", "aux_track": "流水",
        "main_weight": 0.7, "aux_weight": 0.3,
        "logic": "升发肺郁、破除悲观，固摄肾气、平复惊恐"
    },
    "心肾不交": {
        "main_tune": "羽", "main_track": "渔舟唱晚",
        "aux_tune": "徵", "aux_track": "步步高",
        "main_weight": 0.6, "aux_weight": 0.4,
        "logic": "滋肾安神、缓解惊恐，温养心气、提振积极情绪"
    },
    "木火偏亢": {
        "main_tune": "角", "main_track": "春风得意",
        "aux_tune": "羽", "aux_track": "平湖秋月",
        "main_weight": 0.65, "aux_weight": 0.35,
        "logic": "疏肝清火、平复躁怒，潜阳安神、收敛涣散心神"
    }
}

# 单维度分级曲目库 (按脏腑病机 - 高/中/低)
SINGLE_DIMENSION_TRACKS = {
    "xi": {
        "high": {  # 喜志过亢
            "track": "山居秋暝",
            "tune": "徵",
            "logic": "喜志过亢、心气涣散，宁心敛神、平复浮躁",
            "with_aux": ("羽", "平湖秋月", 0.35)
        },
        "middle": {
            "track": "阳春白雪·徵调节选",
            "tune": "徵",
            "logic": "调和心脉、平稳情绪"
        },
        "low": {  # 喜志亏虚
            "track": "步步高",
            "tune": "徵",
            "alt_track": "紫竹调",
            "logic": "补益心气、提振情志"
        }
    },
    "nu": {
        "high": {  # 怒志亢盛
            "track": "鹧鸪飞",
            "tune": "角",
            "alt_track": "春风得意",
            "logic": "疏肝泻火、疏泄躁怒"
        },
        "middle": {
            "track": "胡笳十八拍",
            "tune": "角",
            "logic": "调肝理气、平衡情绪(木金制衡)"
        },
        "low": {  # 怒志郁滞
            "track": "青竹翠影",
            "tune": "角",
            "logic": "生发肝气、舒展情志"
        }
    },
    "si": {
        "high": {  # 思虑过盛
            "track": "春江花月夜",
            "tune": "宫",
            "alt_track": "平沙落雁",
            "logic": "健脾安神、止思除郁"
        },
        "middle": {
            "track": "秋夜梧桐",
            "tune": "宫",
            "logic": "调和脾胃、梳理心神"
        },
        "low": {  # 心神涣散
            "track": "黍离",
            "tune": "宫",
            "logic": "补益中气、凝神定志"
        }
    },
    "bei": {
        "high": {  # 消沉抑郁
            "track": "将军令",
            "tune": "商",
            "alt_track": "金蛇狂舞",
            "logic": "宣肺开郁、提振情志"
        },
        "middle": {
            "track": "白雪",
            "tune": "商",
            "logic": "清肃肺气、舒缓情绪"
        },
        "low": {  # 气机不敛
            "track": "荷塘月色",
            "tune": "商",
            "logic": "收敛肺气、稳定心境"
        }
    },
    "kong": {
        "high": {  # 惊恐不安
            "track": "流水",
            "tune": "羽",
            "alt_track": "渔舟唱晚",
            "logic": "滋肾固神、平复惊怯"
        },
        "middle": {
            "track": "寒江残雪",
            "tune": "羽",
            "logic": "补肾安神、稳固情志"
        },
        "low": {  # 肾气浮越
            "track": "平湖秋月",
            "tune": "羽",
            "logic": "潜阳固肾、收敛心神"
        }
    }
}


def build_prescription(spa_result: Dict) -> Dict:
    """
    根据SPA分析结果生成个性化音乐处方
    """
    dims = spa_result["dimensions"]
    primary = spa_result["primary_emotion"]
    composite = spa_result.get("composite_pattern")

    base = {
        "pattern_type": "single",
        "main_tune": None,
        "main_track_name": None,
        "aux_tune": None,
        "aux_track_name": None,
        "main_weight": 1.0,
        "aux_weight": 0.0,
        "duration": "20-30分钟",
        "frequency": "每日1次",
        "cycle": "4周/疗程",
        "notes": "",
        "logic": ""
    }

    # 稳态平和时所有维度都不需干预
    if all(d["level"] == "稳态平和" for d in dims.values()):
        base["pattern_type"] = "stable"
        base["main_track_name"] = "综合调养曲目"
        base["frequency"] = "每周2-3次"
        base["logic"] = "五志调和、情志稳态，建议持续养护巩固"
        base["notes"] = "保持规律作息与情绪疏导，可间歇聆听五音曲目巩固情志稳态"
        return base

    # 复合证型优先
    if composite and composite in COMPOSITE_PRESCRIPTIONS:
        cfg = COMPOSITE_PRESCRIPTIONS[composite]
        base.update({
            "pattern_type": "composite",
            "composite_pattern": composite,
            "main_tune": cfg["main_tune"],
            "main_track_name": cfg["main_track"],
            "aux_tune": cfg["aux_tune"],
            "aux_track_name": cfg["aux_track"],
            "main_weight": cfg["main_weight"],
            "aux_weight": cfg["aux_weight"],
            "logic": cfg["logic"]
        })
        # 重度使用峻补/清泻
        if dims[primary]["level"] == "重度偏颇":
            base["frequency"] = "每日2次"
            base["notes"] = "重度情志偏颇，建议按疗程持续干预，4周后复测评估"
        elif dims[primary]["level"] == "中度失调":
            base["frequency"] = "每日1-2次"
            base["notes"] = "中度情志失调，注意聆听环境安静避光，避免嘈杂干扰"
        else:
            base["frequency"] = "每日1次"
            base["notes"] = "轻度情志失衡，配合作息规律与适度运动"
        return base

    # 单维度配伍 - 锁定核心失调情志
    primary_dim = dims[primary]
    level = primary_dim["level"]
    if level == "稳态平和":
        # 实际有次级情志失调 - 选次级
        secondary = spa_result["secondary_emotion"]
        primary = secondary
        primary_dim = dims[secondary]
        level = primary_dim["level"]

    if level == "重度偏颇":
        key = "high"
    elif level == "中度失调":
        key = "middle"
    else:
        key = "low"

    cfg = SINGLE_DIMENSION_TRACKS[primary][key]
    base.update({
        "pattern_type": "single",
        "main_tune": cfg["tune"],
        "main_track_name": cfg["track"],
        "logic": cfg["logic"]
    })
    # 喜志过亢需要羽音制衡
    if "with_aux" in cfg:
        aux_tune, aux_track, aux_weight = cfg["with_aux"]
        base.update({
            "aux_tune": aux_tune,
            "aux_track_name": aux_track,
            "aux_weight": aux_weight,
            "main_weight": 1.0 - aux_weight
        })
        base["pattern_type"] = "balanced"

    if level == "重度偏颇":
        base["frequency"] = "每日2次"
    elif level == "中度失调":
        base["frequency"] = "每日1-2次"
    else:
        base["frequency"] = "每日1次"

    base["notes"] = f"{DIMENSION_NAMES[primary]}{level}，建议按疗程持续干预，4周后复测评估"
    return base
