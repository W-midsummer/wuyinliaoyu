"""
SPA 同异反集对分析核心算法引擎

算法严格遵循赵克勤标准：
- 1分→a=1.0, b=0.0, c=0.0 (完全契合平和态)
- 2分→a=0.75, b=0.25, c=0.0
- 3分→a=0.5, b=0.5, c=0.0 (中介态)
- 4分→a=0.25, b=0.5, c=0.25 (轻度失调)
- 5分→a=0.0, b=0.25, c=0.75 (重度失调)

态势度: S = ā / (c̄ + 0.001)
分级: S≥5 稳态平和 | 2≤S<5 轻度失衡 | 1≤S<2 中度失调 | S<1 重度偏颇
"""

from typing import Dict, List, Tuple
import json

# 五级Likert量表同异反专属赋值规则
SCORE_TO_ABC = {
    1: (1.00, 0.00, 0.00),  # 非常不符合 - 完全契合平和态
    2: (0.75, 0.25, 0.00),  # 比较不符合
    3: (0.50, 0.50, 0.00),  # 难以确定 - 中介不确定态
    4: (0.25, 0.50, 0.25),  # 比较符合 - 轻度情志失调
    5: (0.00, 0.25, 0.75),  # 非常符合 - 重度情志对立失调
}

# 五维度定义
DIMENSIONS = ["xi", "nu", "si", "bei", "kong"]
DIMENSION_NAMES = {
    "xi": "喜志", "nu": "怒志", "si": "思志",
    "bei": "悲志", "kong": "恐志"
}
DIMENSION_TUNES = {
    "xi": "徵", "nu": "角", "si": "宫",
    "bei": "商", "kong": "羽"
}
DIMENSION_ELEMENTS = {
    "xi": "火", "nu": "木", "si": "土",
    "bei": "金", "kong": "水"
}
DIMENSION_ORGANS = {
    "xi": "心", "nu": "肝", "si": "脾",
    "bei": "肺", "kong": "肾"
}

# 失衡等级判定
def classify_level(S: float) -> str:
    """根据S值判定失衡等级"""
    if S >= 5:
        return "稳态平和"
    elif S >= 2:
        return "轻度失衡"
    elif S >= 1:
        return "中度失调"
    else:
        return "重度偏颇"


def get_intervention_strategy(level: str) -> str:
    """根据等级返回干预策略"""
    return {
        "稳态平和": "养护巩固",
        "轻度失衡": "调和型",
        "中度失调": "补泻兼施",
        "重度偏颇": "专项清泻/峻补"
    }.get(level, "调和型")


def check_validity(answers: List[int]) -> Tuple[bool, str]:
    """
    校验作答有效性
    - 全部满分 / 全部低分 视为无效
    - 必须50题全部作答
    - 每题必须在1-5之间
    """
    if not answers or len(answers) != 50:
        return False, "作答不完整，需完成全部50题"

    for i, a in enumerate(answers):
        if not isinstance(a, int) or a < 1 or a > 5:
            return False, f"第{i+1}题答案无效，应在1-5分之间"

    if all(a == 5 for a in answers):
        return False, "全部选5分(非常符合)，判为无效问卷"
    if all(a == 1 for a in answers):
        return False, "全部选1分(非常不符合)，判为无效问卷"
    if all(a == 3 for a in answers):
        return False, "全部选3分(难以确定)，判为无效问卷"

    return True, ""


def split_by_dimension(answers: List[int]) -> Dict[str, List[int]]:
    """将50题按5维度拆分，每维度10题"""
    if len(answers) != 50:
        raise ValueError("答案数量必须为50")
    return {
        "xi":   answers[0:10],    # 喜志 第1-10题
        "nu":   answers[10:20],   # 怒志 第11-20题
        "si":   answers[20:30],   # 思志 第21-30题
        "bei":  answers[30:40],   # 悲志 第31-40题
        "kong": answers[40:50],   # 恐志 第41-50题
    }


def calculate_dimension_abc(dim_answers: List[int]) -> Tuple[float, float, float]:
    """
    计算单维度的平均同值ā、平均异值b̄、平均反值c̄
    公式: ā = Σa/10, b̄ = Σb/10, c̄ = Σc/10
    """
    total_a, total_b, total_c = 0.0, 0.0, 0.0
    for score in dim_answers:
        a, b, c = SCORE_TO_ABC[score]
        total_a += a
        total_b += b
        total_c += c
    n = len(dim_answers)
    return total_a / n, total_b / n, total_c / n


def calculate_S(a_bar: float, c_bar: float) -> float:
    """
    态势度 S = ā / (c̄ + 0.001)
    加0.001规避分母为0
    """
    return a_bar / (c_bar + 0.001)


def full_spa_analysis(answers: List[int]) -> Dict:
    """
    完整SPA分析入口
    返回: 各维度a/b/c/S/level + 主次情志 + 复合证型
    """
    is_valid, reason = check_validity(answers)
    if not is_valid:
        return {
            "is_valid": False,
            "invalid_reason": reason,
            "dimensions": {},
            "primary_emotion": None,
            "secondary_emotion": None,
            "composite_pattern": None
        }

    dim_answers = split_by_dimension(answers)
    result = {
        "is_valid": True,
        "invalid_reason": None,
        "dimensions": {},
        "primary_emotion": None,
        "secondary_emotion": None,
        "composite_pattern": None,
        "all_levels": []
    }

    S_values = {}
    for dim in DIMENSIONS:
        a_bar, b_bar, c_bar = calculate_dimension_abc(dim_answers[dim])
        S = calculate_S(a_bar, c_bar)
        level = classify_level(S)
        result["dimensions"][dim] = {
            "name": DIMENSION_NAMES[dim],
            "a": round(a_bar, 4),
            "b": round(b_bar, 4),
            "c": round(c_bar, 4),
            "S": round(S, 4),
            "level": level,
            "raw_score": sum(dim_answers[dim]),
            "strategy": get_intervention_strategy(level)
        }
        S_values[dim] = S
        result["all_levels"].append(level)

    # 主次情志判定 - S值越小越失调
    sorted_dims = sorted(S_values.items(), key=lambda x: x[1])
    result["primary_emotion"] = sorted_dims[0][0]
    result["secondary_emotion"] = sorted_dims[1][0]

    # 复合证型判定：只要有 ≥2 个维度失衡（包含轻/中/重），就识别复合证型
    heavy_dims = [d for d in result["dimensions"] if result["dimensions"][d]["level"] != "稳态平和"]
    if len(heavy_dims) >= 2:
        result["composite_pattern"] = detect_composite_pattern(heavy_dims)

    return result


def detect_composite_pattern(heavy_dims: List[str]) -> str:
    """根据五行生克规则检测复合证型"""
    heavy_set = set(heavy_dims)
    # 木郁土壅：怒+思
    if {"nu", "si"} <= heavy_set:
        return "木郁土壅"
    # 土金郁滞：思+悲
    if {"si", "bei"} <= heavy_set:
        return "土金郁滞"
    # 金水不宁：悲+恐
    if {"bei", "kong"} <= heavy_set:
        return "金水不宁"
    # 心肾不交：喜+恐
    if {"xi", "kong"} <= heavy_set:
        return "心肾不交"
    # 木火偏亢：怒+喜
    if {"nu", "xi"} <= heavy_set:
        return "木火偏亢"
    return "多维复合失调"


if __name__ == "__main__":
    # 单元测试
    test_answers = [3]*50  # 全部3分应无效
    print(json.dumps(full_spa_analysis(test_answers), ensure_ascii=False, indent=2))

    test_answers = [2]*10 + [4]*10 + [5]*10 + [3]*10 + [2]*10
    print(json.dumps(full_spa_analysis(test_answers), ensure_ascii=False, indent=2))
