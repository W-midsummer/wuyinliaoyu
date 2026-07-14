"""
五音疗愈干预模块路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models import MusicTrack, MusicPrescription, Assessment, ListeningRecord

router = APIRouter(prefix="/api/intervention", tags=["五音干预"])


@router.get("/tracks")
def get_tracks(
    tune: Optional[str] = None,
    emotion: Optional[str] = None,
    level: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取五音曲目（可按音律/情志/等级筛选）"""
    q = db.query(MusicTrack)
    if tune:
        q = q.filter(MusicTrack.tune == tune)
    if emotion:
        q = q.filter(MusicTrack.emotion == emotion)
    if level:
        q = q.filter(MusicTrack.level == level)
    tracks = q.all()
    return {
        "code": 0,
        "data": [
            {
                "id": t.id,
                "name": t.name,
                "tune": t.tune,
                "element": t.element,
                "organ": t.organ,
                "emotion": t.emotion,
                "effect": t.effect,
                "indication": t.indication,
                "level": t.level,
                "duration": t.duration,
                "description": t.description,
                "audio_url": t.audio_url
            } for t in tracks
        ]
    }


@router.get("/track/{track_id}")
def get_track_detail(track_id: int, db: Session = Depends(get_db)):
    """获取曲目详情"""
    t = db.query(MusicTrack).filter_by(id=track_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="曲目不存在")
    return {
        "code": 0,
        "data": {
            "id": t.id,
            "name": t.name,
            "tune": t.tune,
            "element": t.element,
            "organ": t.organ,
            "emotion": t.emotion,
            "effect": t.effect,
            "indication": t.indication,
            "level": t.level,
            "duration": t.duration,
            "description": t.description,
            "audio_url": t.audio_url
        }
    }


@router.get("/prescription/{assessment_id}")
def get_prescription(assessment_id: int, db: Session = Depends(get_db)):
    """根据测评ID获取音乐处方"""
    p = db.query(MusicPrescription).filter_by(assessment_id=assessment_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="音乐处方不存在")

    main_track = db.query(MusicTrack).filter_by(id=p.main_track_id).first() if p.main_track_id else None
    aux_track = db.query(MusicTrack).filter_by(id=p.aux_track_id).first() if p.aux_track_id else None

    return {
        "code": 0,
        "data": {
            "id": p.id,
            "assessment_id": p.assessment_id,
            "pattern_type": p.pattern_type,
            "composite_pattern": p.composite_pattern,
            "main_tune": p.main_tune,
            "main_track_name": p.main_track_name,
            "aux_tune": p.aux_tune,
            "aux_track_name": p.aux_track_name,
            "main_weight": p.main_weight,
            "aux_weight": p.aux_weight,
            "duration": p.duration,
            "frequency": p.frequency,
            "cycle": p.cycle,
            "notes": p.notes,
            "main_track": {
                "id": main_track.id, "name": main_track.name, "tune": main_track.tune,
                "effect": main_track.effect, "indication": main_track.indication,
                "duration": main_track.duration, "audio_url": main_track.audio_url
            } if main_track else None,
            "aux_track": {
                "id": aux_track.id, "name": aux_track.name, "tune": aux_track.tune,
                "effect": aux_track.effect, "indication": aux_track.indication,
                "duration": aux_track.duration, "audio_url": aux_track.audio_url
            } if aux_track else None
        }
    }


@router.post("/listen")
def record_listening(
    prescription_id: int,
    track_id: int,
    duration_minutes: int = 0,
    completed: bool = False,
    user_id: Optional[int] = None,
    guest_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """记录聆听日志"""
    rec = ListeningRecord(
        user_id=user_id,
        guest_id=guest_id,
        prescription_id=prescription_id,
        track_id=track_id,
        duration_minutes=duration_minutes,
        completed=completed
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"code": 0, "message": "聆听记录已保存", "data": {"id": rec.id}}


@router.get("/listen/history")
def get_listening_history(
    user_id: Optional[int] = None,
    guest_id: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取聆听历史"""
    q = db.query(ListeningRecord)
    if user_id:
        q = q.filter(ListeningRecord.user_id == user_id)
    elif guest_id:
        q = q.filter(ListeningRecord.guest_id == guest_id)
    records = q.order_by(ListeningRecord.listened_at.desc()).limit(limit).all()
    return {
        "code": 0,
        "data": [
            {
                "id": r.id,
                "track_id": r.track_id,
                "duration_minutes": r.duration_minutes,
                "completed": r.completed,
                "listened_at": r.listened_at.isoformat() if r.listened_at else None
            } for r in records
        ]
    }


@router.get("/composite-patterns")
def get_composite_patterns():
    """获取所有复合情志配伍方案"""
    return {
        "code": 0,
        "data": [
            {
                "name": "木郁土壅",
                "condition": "怒志重度 + 思志重度",
                "main_tune": "角", "main_track": "鹧鸪飞",
                "aux_tune": "宫", "aux_track": "春江花月夜",
                "ratio": "70% + 30%",
                "logic": "先疏肝泻火、疏解躁怒，再健脾止思、破除内耗"
            },
            {
                "name": "土金郁滞",
                "condition": "思志重度 + 悲志重度",
                "main_tune": "宫", "main_track": "平沙落雁",
                "aux_tune": "商", "aux_track": "白雪",
                "ratio": "70% + 30%",
                "logic": "健脾宁神、终止思虑反刍，宣肺开郁、提振消沉心境"
            },
            {
                "name": "金水不宁",
                "condition": "悲志重度 + 恐志重度",
                "main_tune": "商", "main_track": "将军令",
                "aux_tune": "羽", "aux_track": "流水",
                "ratio": "70% + 30%",
                "logic": "升发肺郁、破除悲观，固摄肾气、平复惊恐"
            },
            {
                "name": "心肾不交",
                "condition": "喜志低度 + 恐志重度",
                "main_tune": "羽", "main_track": "渔舟唱晚",
                "aux_tune": "徵", "aux_track": "步步高",
                "ratio": "60% + 40%",
                "logic": "滋肾安神、缓解惊恐，温养心气、提振积极情绪"
            },
            {
                "name": "木火偏亢",
                "condition": "怒志重度 + 喜志过亢",
                "main_tune": "角", "main_track": "春风得意",
                "aux_tune": "羽", "aux_track": "平湖秋月",
                "ratio": "65% + 35%",
                "logic": "疏肝清火、平复躁怒，潜阳安神、收敛涣散心神"
            }
        ]
    }
