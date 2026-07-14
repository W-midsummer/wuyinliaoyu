"""
测评模块路由 - 量表说明、答题、提交
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Question, Assessment, SPAResult, MusicPrescription, MusicTrack, AuditLog, User
from ..schemas import (
    QuestionOut, AssessmentSubmit, AssessmentOut, SPAResultOut,
    DimensionResult, PrescriptionOut, MusicTrackOut
)
from ..spa_engine import full_spa_analysis, check_validity
from ..music_matcher import build_prescription
from app.auth_utils import get_current_user

router = APIRouter(prefix="/api/assessment", tags=["测评模块"])


@router.get("/questions", response_model=List[QuestionOut])
def get_questions(db: Session = Depends(get_db)):
    """获取全部50道测评题目（按维度、题号排序）"""
    questions = db.query(Question).order_by(Question.id).all()
    return questions


@router.get("/questions/grouped")
def get_questions_grouped(db: Session = Depends(get_db)):
    """获取按维度分组的测评题目"""
    questions = db.query(Question).order_by(Question.id).all()
    groups = {}
    for q in questions:
        if q.dimension not in groups:
            groups[q.dimension] = {
                "dimension": q.dimension,
                "name": q.dimension_name,
                "items": []
            }
        groups[q.dimension]["items"].append({
            "id": q.id,
            "sequence": q.sequence,
            "content": q.content
        })
    return list(groups.values())


@router.post("/submit")
def submit_assessment(payload: AssessmentSubmit, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    """
    提交问卷答案
    1. 校验有效性
    2. SPA计算
    3. 生成音乐处方
    4. 持久化
    """
    answers = payload.answers
    is_valid, reason = check_validity(answers)

    # 创建测评记录 - 登录用户自动关联user_id
    user_id = payload.user_id or (current_user.id if current_user else None)
    guest_id = payload.guest_id if not user_id else None
    assessment = Assessment(
        user_id=user_id,
        guest_id=guest_id,
        answers=answers,
        is_valid=is_valid,
        invalid_reason=reason if not is_valid else None
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    if not is_valid:
        return {
            "code": 400,
            "message": reason,
            "data": {"assessment_id": assessment.id, "is_valid": False}
        }

    # SPA计算
    spa_result = full_spa_analysis(answers)

    # 持久化SPA结果
    spa_record = SPAResult(assessment_id=assessment.id)
    for dim_key, dim_key_cn in [("xi", "xi"), ("nu", "nu"), ("si", "si"), ("bei", "bei"), ("kong", "kong")]:
        d = spa_result["dimensions"][dim_key]
        setattr(spa_record, f"{dim_key}_a", d["a"])
        setattr(spa_record, f"{dim_key}_b", d["b"])
        setattr(spa_record, f"{dim_key}_c", d["c"])
        setattr(spa_record, f"{dim_key}_S", d["S"])
        setattr(spa_record, f"{dim_key}_level", d["level"])
    spa_record.primary_emotion = spa_result["primary_emotion"]
    spa_record.secondary_emotion = spa_result["secondary_emotion"]
    spa_record.composite_pattern = spa_result.get("composite_pattern")
    db.add(spa_record)

    # 演算日志
    for dim_key, d in spa_result["dimensions"].items():
        log = AuditLog(
            assessment_id=assessment.id,
            step=f"SPA-{d['name']}",
            detail=f"ā={d['a']}, b̄={d['b']}, c̄={d['c']}, S={d['S']}, level={d['level']}"
        )
        db.add(log)

    # 生成音乐处方
    prescription_cfg = build_prescription(spa_result)

    # 查找曲目
    main_track = db.query(MusicTrack).filter_by(name=prescription_cfg["main_track_name"]).first() if prescription_cfg.get("main_track_name") else None
    aux_track = db.query(MusicTrack).filter_by(name=prescription_cfg["aux_track_name"]).first() if prescription_cfg.get("aux_track_name") else None

    prescription = MusicPrescription(
        assessment_id=assessment.id,
        pattern_type=prescription_cfg["pattern_type"],
        composite_pattern=prescription_cfg.get("composite_pattern"),
        main_tune=prescription_cfg.get("main_tune"),
        main_track_id=main_track.id if main_track else None,
        aux_tune=prescription_cfg.get("aux_tune"),
        aux_track_id=aux_track.id if aux_track else None,
        main_weight=prescription_cfg["main_weight"],
        aux_weight=prescription_cfg["aux_weight"],
        duration=prescription_cfg["duration"],
        frequency=prescription_cfg["frequency"],
        cycle=prescription_cfg["cycle"],
        notes=prescription_cfg.get("notes")
    )
    db.add(prescription)
    db.commit()
    db.refresh(prescription)

    return {
        "code": 0,
        "message": "测评提交成功",
        "data": {
            "assessment_id": assessment.id,
            "prescription_id": prescription.id,
            "spa_result": spa_result,
            "prescription": prescription_cfg
        }
    }


@router.get("/{assessment_id}")
def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
    """获取测评详情"""
    assessment = db.query(Assessment).filter_by(id=assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="测评记录不存在")

    spa_record = db.query(SPAResult).filter_by(assessment_id=assessment.id).first()
    prescription = db.query(MusicPrescription).filter_by(assessment_id=assessment.id).first()

    spa_dict = None
    if spa_record:
        from ..spa_engine import DIMENSIONS, DIMENSION_NAMES, get_intervention_strategy
        dims = {}
        for dim in DIMENSIONS:
            a = getattr(spa_record, f"{dim}_a")
            b = getattr(spa_record, f"{dim}_b")
            c = getattr(spa_record, f"{dim}_c")
            S = getattr(spa_record, f"{dim}_S")
            level = getattr(spa_record, f"{dim}_level")
            dims[dim] = {
                "name": DIMENSION_NAMES[dim],
                "a": a, "b": b, "c": c, "S": S,
                "level": level,
                "strategy": get_intervention_strategy(level)
            }
        spa_dict = {
            "is_valid": assessment.is_valid,
            "invalid_reason": assessment.invalid_reason,
            "dimensions": dims,
            "primary_emotion": spa_record.primary_emotion,
            "secondary_emotion": spa_record.secondary_emotion,
            "composite_pattern": spa_record.composite_pattern
        }

    return {
        "code": 0,
        "data": {
            "id": assessment.id,
            "user_id": assessment.user_id,
            "guest_id": assessment.guest_id,
            "answers": assessment.answers,
            "is_valid": assessment.is_valid,
            "invalid_reason": assessment.invalid_reason,
            "created_at": assessment.created_at.isoformat() if assessment.created_at else None,
            "spa_result": spa_dict,
            "prescription_id": prescription.id if prescription else None
        }
    }
