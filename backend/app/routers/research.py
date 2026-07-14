"""
科研数据管理路由 - 脱敏数据导出、统计
"""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from sqlalchemy import func
import io

from ..database import get_db
from ..models import Assessment, SPAResult, MusicPrescription, User
from ..spa_engine import DIMENSIONS, DIMENSION_NAMES

try:
    from openpyxl import Workbook
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

router = APIRouter(prefix="/api/research", tags=["科研数据"])


@router.get("/stats/overview")
def stats_overview(db: Session = Depends(get_db)):
    """科研数据总览"""
    total = db.query(Assessment).filter(Assessment.is_valid == True).count()
    invalid = db.query(Assessment).filter(Assessment.is_valid == False).count()

    # 各情志等级分布
    level_dist = {d: {"稳态平和": 0, "轻度失衡": 0, "中度失调": 0, "重度偏颇": 0} for d in DIMENSIONS}
    spas = db.query(SPAResult).all()
    for spa in spas:
        for d in DIMENSIONS:
            lvl = getattr(spa, f"{d}_level")
            if lvl in level_dist[d]:
                level_dist[d][lvl] += 1

    # 复合证型分布
    composite_dist = {}
    for spa in spas:
        if spa.composite_pattern:
            composite_dist[spa.composite_pattern] = composite_dist.get(spa.composite_pattern, 0) + 1

    # 主情志分布
    primary_dist = {DIMENSION_NAMES[d]: 0 for d in DIMENSIONS}
    for spa in spas:
        if spa.primary_emotion:
            primary_dist[DIMENSION_NAMES[spa.primary_emotion]] = primary_dist.get(DIMENSION_NAMES[spa.primary_emotion], 0) + 1

    # 平均S值
    avg_S = {}
    for d in DIMENSIONS:
        vals = [getattr(spa, f"{d}_S") for spa in spas]
        avg_S[DIMENSION_NAMES[d]] = round(sum(vals)/len(vals), 3) if vals else 0

    return {
        "code": 0,
        "data": {
            "total_assessments": total,
            "invalid_assessments": invalid,
            "valid_rate": round(total / (total + invalid) * 100, 1) if (total + invalid) > 0 else 0,
            "level_distribution": level_dist,
            "composite_distribution": composite_dist,
            "primary_distribution": primary_dist,
            "average_S": avg_S
        }
    }


@router.get("/stats/dimension/{dimension}")
def stats_dimension(dimension: str, db: Session = Depends(get_db)):
    """单维度深度分析"""
    if dimension not in DIMENSIONS:
        return {"code": 400, "message": "维度无效"}

    spas = db.query(SPAResult).all()
    s_values = [getattr(spa, f"{dimension}_S") for spa in spas]
    levels = [getattr(spa, f"{dimension}_level") for spa in spas]

    # S值分桶
    bins = {"0-1": 0, "1-2": 0, "2-5": 0, "5+": 0}
    for s in s_values:
        if s < 1: bins["0-1"] += 1
        elif s < 2: bins["1-2"] += 1
        elif s < 5: bins["2-5"] += 1
        else: bins["5+"] += 1

    return {
        "code": 0,
        "data": {
            "dimension": DIMENSION_NAMES[dimension],
            "sample_size": len(s_values),
            "S_distribution": bins,
            "S_stats": {
                "mean": round(sum(s_values)/len(s_values), 3) if s_values else 0,
                "max": round(max(s_values), 3) if s_values else 0,
                "min": round(min(s_values), 3) if s_values else 0
            },
            "level_count": {
                "稳态平和": levels.count("稳态平和"),
                "轻度失衡": levels.count("轻度失衡"),
                "中度失调": levels.count("中度失调"),
                "重度偏颇": levels.count("重度偏颇")
            }
        }
    }


@router.get("/export/all")
def export_all(db: Session = Depends(get_db)):
    """导出全部脱敏数据为Excel"""
    if not HAS_OPENPYXL:
        return {"code": 500, "message": "openpyxl未安装"}

    assessments = db.query(Assessment).filter(Assessment.is_valid == True).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "科研标准化数据集"

    headers = [
        "测评ID", "时间", "匿名编号",
        "喜志a", "喜志b", "喜志c", "喜志S", "喜志等级",
        "怒志a", "怒志b", "怒志c", "怒志S", "怒志等级",
        "思志a", "思志b", "思志c", "思志S", "思志等级",
        "悲志a", "悲志b", "悲志c", "悲志S", "悲志等级",
        "恐志a", "恐志b", "恐志c", "恐志S", "恐志等级",
        "核心情志", "兼夹情志", "复合证型"
    ]
    ws.append(headers)

    for a in assessments:
        spa = db.query(SPAResult).filter_by(assessment_id=a.id).first()
        if not spa:
            continue
        anon_id = f"A{a.id:05d}"
        row = [a.id, a.created_at.strftime("%Y-%m-%d %H:%M:%S") if a.created_at else "", anon_id]
        for d in DIMENSIONS:
            row.extend([
                getattr(spa, f"{d}_a"),
                getattr(spa, f"{d}_b"),
                getattr(spa, f"{d}_c"),
                getattr(spa, f"{d}_S"),
                getattr(spa, f"{d}_level")
            ])
        row.extend([DIMENSION_NAMES.get(spa.primary_emotion, ''), DIMENSION_NAMES.get(spa.secondary_emotion, ''), spa.composite_pattern or ""])
        ws.append(row)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=wuyin_research_data.xlsx"}
    )
