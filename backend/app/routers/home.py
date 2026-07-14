"""
首页与系统信息路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models import Assessment, SPAResult, MusicTrack, Question

router = APIRouter(prefix="/api/home", tags=["首页"])


@router.get("/info")
def home_info(db: Session = Depends(get_db)):
    """首页展示信息"""
    track_count = db.query(MusicTrack).count()
    question_count = db.query(Question).count()
    assessment_count = db.query(Assessment).filter(Assessment.is_valid == True).count()

    return {
        "code": 0,
        "data": {
            "system_name": "基于同异反SPA模型的中医五志五音疗愈数字化干预系统",
            "version": "1.0.0",
            "model_author": "赵克勤 同异反集对分析(SPA)",
            "theory_basis": "《黄帝内经》五志-五脏-五音理论",
            "core_algorithm": "赵克勤同异反集对分析(SPA)数学模型",
            "stats": {
                "total_tracks": track_count,
                "total_questions": question_count,
                "total_assessments": assessment_count
            },
            "five_emotions": [
                {"emotion": "喜", "organ": "心", "tune": "徵", "element": "火", "color": "#E74C3C"},
                {"emotion": "怒", "organ": "肝", "tune": "角", "element": "木", "color": "#27AE60"},
                {"emotion": "思", "organ": "脾", "tune": "宫", "element": "土", "color": "#F39C12"},
                {"emotion": "悲", "organ": "肺", "tune": "商", "element": "金", "color": "#ECF0F1"},
                {"emotion": "恐", "organ": "肾", "tune": "羽", "element": "水", "color": "#2C3E50"}
            ],
            "five_levels": [
                {"level": "稳态平和", "S_range": "S≥5", "strategy": "养护巩固", "color": "#27AE60"},
                {"level": "轻度失衡", "S_range": "2≤S<5", "strategy": "调和型", "color": "#F1C40F"},
                {"level": "中度失调", "S_range": "1≤S<2", "strategy": "补泻兼施", "color": "#E67E22"},
                {"level": "重度偏颇", "S_range": "S<1", "strategy": "专项清泻/峻补", "color": "#C0392B"}
            ]
        }
    }


@router.get("/features")
def get_features():
    """系统核心功能介绍"""
    return {
        "code": 0,
        "data": [
            {
                "id": 1, "icon": "🏠", "title": "首页科普",
                "desc": "系统总览、理论展示、功能导航、学术背书"
            },
            {
                "id": 2, "icon": "📋", "title": "标准化测评",
                "desc": "50题五级Likert量表，五维度全覆盖，自动校验有效性"
            },
            {
                "id": 3, "icon": "📊", "title": "SPA数理分析",
                "desc": "同异反赋值、三元联系数、态势度S值、四级分级、智能主次判定"
            },
            {
                "id": 4, "icon": "🎵", "title": "智能五音干预",
                "desc": "徵角宫商羽五行曲目，五行生克复合配伍，个性化处方生成"
            },
            {
                "id": 5, "icon": "📁", "title": "个人健康档案",
                "desc": "历次测评存档、动态趋势曲线、PDF/Excel双版本导出"
            },
            {
                "id": 6, "icon": "🔬", "title": "科研数据管理",
                "desc": "脱敏存储、批量导出Excel、统计报表、模型溯源日志"
            },
            {
                "id": 7, "icon": "📚", "title": "学术智库",
                "desc": "中医五志理论溯源、SPA模型原理、GB/T 7714参考文献"
            },
            {
                "id": 8, "icon": "⚙️", "title": "后台管理",
                "desc": "用户管理、曲库管理、算法参数配置、数据备份"
            }
        ]
    }
