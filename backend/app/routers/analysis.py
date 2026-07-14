"""
SPA分析模块路由 - 数理报告可视化
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict

from ..database import get_db
from ..models import Assessment, SPAResult, MusicPrescription
from ..spa_engine import DIMENSIONS, DIMENSION_NAMES

router = APIRouter(prefix="/api/analysis", tags=["SPA分析"])


@router.get("/report/{assessment_id}")
def get_spa_report(assessment_id: int, db: Session = Depends(get_db)):
    """获取SPA分析报告(可视化数据)"""
    spa = db.query(SPAResult).filter_by(assessment_id=assessment_id).first()
    if not spa:
        raise HTTPException(status_code=404, detail="SPA分析结果不存在")

    # 雷达图数据
    radar = {
        "indicator": [
            {"name": f"{DIMENSION_NAMES[d]}(S值)", "max": 10} for d in DIMENSIONS
        ],
        "data": [
            {
                "value": [round(getattr(spa, f"{d}_S"), 2) for d in DIMENSIONS],
                "name": "情志态势度S值"
            }
        ]
    }

    # 同异反参数柱状图
    bar = {
        "categories": [DIMENSION_NAMES[d] for d in DIMENSIONS],
        "series": [
            {
                "name": "同值ā",
                "data": [round(getattr(spa, f"{d}_a"), 3) for d in DIMENSIONS]
            },
            {
                "name": "异值b̄",
                "data": [round(getattr(spa, f"{d}_b"), 3) for d in DIMENSIONS]
            },
            {
                "name": "反值c̄",
                "data": [round(getattr(spa, f"{d}_c"), 3) for d in DIMENSIONS]
            }
        ]
    }

    # 失衡等级分布
    levels = [getattr(spa, f"{d}_level") for d in DIMENSIONS]
    level_dist = {
        "稳态平和": levels.count("稳态平和"),
        "轻度失衡": levels.count("轻度失衡"),
        "中度失调": levels.count("中度失调"),
        "重度偏颇": levels.count("重度偏颇")
    }
    pie = {
        "data": [{"name": k, "value": v} for k, v in level_dist.items() if v > 0]
    }

    # 联系数详情
    contact_numbers = {}
    for d in DIMENSIONS:
        a = getattr(spa, f"{d}_a")
        b = getattr(spa, f"{d}_b")
        c = getattr(spa, f"{d}_c")
        contact_numbers[d] = {
            "name": DIMENSION_NAMES[d],
            "U": f"{a:.3f} + {b:.3f}i + {c:.3f}j",
            "S": round(getattr(spa, f"{d}_S"), 4)
        }

    return {
        "code": 0,
        "data": {
            "assessment_id": assessment_id,
            "primary_emotion": spa.primary_emotion,
            "secondary_emotion": spa.secondary_emotion,
            "composite_pattern": spa.composite_pattern,
            "radar_chart": radar,
            "bar_chart": bar,
            "pie_chart": pie,
            "contact_numbers": contact_numbers
        }
    }


@router.get("/formula")
def get_formulas():
    """获取SPA核心公式（科普展示用）"""
    return {
        "code": 0,
        "data": {
            "title": "赵克勤同异反集对分析(SPA)核心公式",
            "formulas": [
                {
                    "name": "同异反赋值规则",
                    "expression": "1→(1.0,0.0,0.0) | 2→(0.75,0.25,0.0) | 3→(0.5,0.5,0.0) | 4→(0.25,0.5,0.25) | 5→(0.0,0.25,0.75)",
                    "description": "五级Likert量表同异反专属赋值，严格遵循a+b+c=1归一化"
                },
                {
                    "name": "三元联系数",
                    "expression": "U = ā + b̄i + c̄j",
                    "description": "i为差异不确定系数(-1≤i≤1)，j为对立系数(固定-1)"
                },
                {
                    "name": "情志态势度",
                    "expression": "S = ā / (c̄ + 0.001)",
                    "description": "加极小值0.001规避分母为0，判定情志失衡程度与趋势"
                },
                {
                    "name": "四级失衡判定",
                    "expression": "S≥5 稳态平和 | 2≤S<5 轻度失衡 | 1≤S<2 中度失调 | S<1 重度偏颇",
                    "description": "依据SPA模型分级标准，划分四级情志状态"
                }
            ]
        }
    }
