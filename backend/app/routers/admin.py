"""
后台管理路由 - 曲库/用户/参数管理
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import os

from ..database import get_db
from ..models import MusicTrack, Setting, User, Assessment, Question, AuditLog
from ..auth_utils import require_admin

router = APIRouter(prefix="/api/admin", tags=["后台管理"], dependencies=[Depends(require_admin)])


# ============= 曲库管理 =============
@router.get("/tracks")
def admin_list_tracks(db: Session = Depends(get_db)):
    return {
        "code": 0,
        "data": [
            {
                "id": t.id, "name": t.name, "tune": t.tune, "element": t.element,
                "organ": t.organ, "emotion": t.emotion, "effect": t.effect,
                "indication": t.indication, "level": t.level, "duration": t.duration,
                "description": t.description
            } for t in db.query(MusicTrack).order_by(MusicTrack.id).all()
        ]
    }


@router.post("/tracks")
def admin_create_track(payload: dict, db: Session = Depends(get_db)):
    t = MusicTrack(
        name=payload["name"],
        tune=payload["tune"],
        element=payload["element"],
        organ=payload["organ"],
        emotion=payload["emotion"],
        effect=payload.get("effect", ""),
        indication=payload.get("indication", ""),
        level=payload.get("level", "all"),
        duration=payload.get("duration", "20-30分钟"),
        description=payload.get("description", ""),
        audio_url=payload.get("audio_url", "")
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return {"code": 0, "message": "曲目已添加", "data": {"id": t.id}}


@router.put("/tracks/{track_id}")
def admin_update_track(track_id: int, payload: dict, db: Session = Depends(get_db)):
    t = db.query(MusicTrack).filter_by(id=track_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="曲目不存在")
    for key in ["name", "tune", "element", "organ", "emotion", "effect", "indication", "level", "duration", "description", "audio_url"]:
        if key in payload:
            setattr(t, key, payload[key])
    db.commit()
    return {"code": 0, "message": "曲目已更新"}


@router.delete("/tracks/{track_id}")
def admin_delete_track(track_id: int, db: Session = Depends(get_db)):
    t = db.query(MusicTrack).filter_by(id=track_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="曲目不存在")
    db.delete(t)
    db.commit()
    return {"code": 0, "message": "曲目已删除"}


# ============= 用户管理 =============
@router.get("/users")
def admin_list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return {
        "code": 0,
        "data": [
            {
                "id": u.id, "username": u.username, "nickname": u.nickname,
                "role": u.role, "created_at": u.created_at.isoformat() if u.created_at else None
            } for u in users
        ]
    }


@router.post("/users")
def admin_create_user(payload: dict, db: Session = Depends(get_db)):
    if db.query(User).filter_by(username=payload["username"]).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    u = User(
        username=payload["username"],
        nickname=payload.get("nickname", ""),
        role=payload.get("role", "user")
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return {"code": 0, "message": "用户已创建", "data": {"id": u.id}}


# ============= 测评数据管理 =============
@router.get("/assessments")
def admin_list_assessments(
    skip: int = 0,
    limit: int = 50,
    valid: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Assessment)
    if valid is not None:
        q = q.filter(Assessment.is_valid == valid)
    total = q.count()
    items = q.order_by(Assessment.created_at.desc()).offset(skip).limit(limit).all()
    return {
        "code": 0,
        "data": {
            "total": total,
            "items": [
                {
                    "id": a.id,
                    "user_id": a.user_id,
                    "guest_id": a.guest_id,
                    "is_valid": a.is_valid,
                    "invalid_reason": a.invalid_reason,
                    "created_at": a.created_at.isoformat() if a.created_at else None
                } for a in items
            ]
        }
    }


@router.delete("/assessments/{assessment_id}")
def admin_delete_assessment(assessment_id: int, db: Session = Depends(get_db)):
    a = db.query(Assessment).filter_by(id=assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="测评记录不存在")
    db.delete(a)
    db.commit()
    return {"code": 0, "message": "测评记录已删除"}


# ============= SPA算法参数 =============
@router.get("/settings")
def admin_get_settings(db: Session = Depends(get_db)):
    return {
        "code": 0,
        "data": [
            {"key": s.key, "value": s.value, "description": s.description}
            for s in db.query(Setting).all()
        ]
    }


@router.put("/settings/{key}")
def admin_update_setting(key: str, payload: dict, db: Session = Depends(get_db)):
    s = db.query(Setting).filter_by(key=key).first()
    if not s:
        s = Setting(key=key, value=payload.get("value", ""), description=payload.get("description", ""))
        db.add(s)
    else:
        s.value = payload.get("value", s.value)
        if "description" in payload:
            s.description = payload["description"]
    db.commit()
    return {"code": 0, "message": "设置已更新"}


# ============= 题目管理 =============
@router.get("/questions")
def admin_list_questions(db: Session = Depends(get_db)):
    return {
        "code": 0,
        "data": [
            {
                "id": q.id, "dimension": q.dimension, "dimension_name": q.dimension_name,
                "sequence": q.sequence, "content": q.content
            } for q in db.query(Question).order_by(Question.id).all()
        ]
    }


# ============= 数据概览 =============
@router.get("/dashboard")
def admin_dashboard(db: Session = Depends(get_db)):
    return {
        "code": 0,
        "data": {
            "users_count": db.query(User).count(),
            "assessments_count": db.query(Assessment).count(),
            "valid_assessments": db.query(Assessment).filter(Assessment.is_valid == True).count(),
            "tracks_count": db.query(MusicTrack).count(),
            "questions_count": db.query(Question).count()
        }
    }


@router.get("/audit-logs")
def get_audit_logs(assessment_id: Optional[int] = None, limit: int = 50, db: Session = Depends(get_db)):
    """查询SPA演算溯源日志"""
    q = db.query(AuditLog).join(Assessment)
    if assessment_id:
        q = q.filter(AuditLog.assessment_id == assessment_id)
    logs = q.order_by(AuditLog.created_at.desc()).limit(limit).all()
    return {
        "code": 0,
        "data": [{
            "id": l.id,
            "assessment_id": l.assessment_id,
            "step": l.step,
            "detail": l.detail,
            "time": l.created_at.strftime("%Y-%m-%d %H:%M:%S") if l.created_at else ""
        } for l in logs]
    }


@router.get("/backup")
def backup_database():
    """下载数据库备份（SQLite文件）"""
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "wuyin_healing.db")
    if not os.path.exists(db_path):
        raise HTTPException(status_code=404, detail="数据库文件不存在")
    return FileResponse(
        db_path,
        media_type="application/octet-stream",
        filename=f"wuyin_healing_backup_{os.path.getmtime(db_path):.0f}.db"
    )
