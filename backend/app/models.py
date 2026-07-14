"""
SQLAlchemy 数据库模型
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone, timedelta
from .database import Base

# 北京时间 (UTC+8)
BEIJING_TZ = timezone(timedelta(hours=8))
def beijing_now():
    return datetime.now(BEIJING_TZ).replace(tzinfo=None)  # SQLite 不支持时区，去掉 tzinfo


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False, default="")
    nickname = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(10), nullable=True)
    phone = Column(String(20), nullable=True)
    role = Column(String(20), default="user")  # user / admin
    created_at = Column(DateTime, default=beijing_now)

    assessments = relationship("Assessment", back_populates="user")


class Question(Base):
    """测评题目表 - 50题五志问卷"""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    dimension = Column(String(20), nullable=False, index=True)  # xi/nu/si/bei/kong
    dimension_name = Column(String(20), nullable=False)  # 喜/怒/思/悲/恐
    sequence = Column(Integer, nullable=False)  # 题号1-10
    content = Column(Text, nullable=False)
    is_reversed = Column(Boolean, default=False)  # 是否反向计分题


class Assessment(Base):
    """测评记录表"""
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(100), nullable=True, index=True)  # 匿名用户ID
    answers = Column(JSON, nullable=False)  # 50个答案[1-5]
    is_valid = Column(Boolean, default=True)  # 是否有效
    invalid_reason = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=beijing_now, index=True)

    user = relationship("User", back_populates="assessments")
    spa_result = relationship("SPAResult", back_populates="assessment", uselist=False)
    prescription = relationship("MusicPrescription", back_populates="assessment", uselist=False)


class SPAResult(Base):
    """SPA分析结果表"""
    __tablename__ = "spa_results"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), unique=True, nullable=False)
    # 五志三参数(ā/b̄/c̄) - 同异反均值
    xi_a = Column(Float); xi_b = Column(Float); xi_c = Column(Float); xi_S = Column(Float); xi_level = Column(String(20))
    nu_a = Column(Float); nu_b = Column(Float); nu_c = Column(Float); nu_S = Column(Float); nu_level = Column(String(20))
    si_a = Column(Float); si_b = Column(Float); si_c = Column(Float); si_S = Column(Float); si_level = Column(String(20))
    bei_a = Column(Float); bei_b = Column(Float); bei_c = Column(Float); bei_S = Column(Float); bei_level = Column(String(20))
    kong_a = Column(Float); kong_b = Column(Float); kong_c = Column(Float); kong_S = Column(Float); kong_level = Column(String(20))
    # 主次情志
    primary_emotion = Column(String(20))  # 核心失调情志
    secondary_emotion = Column(String(20))  # 兼夹情志
    composite_pattern = Column(String(50), nullable=True)  # 复合证型
    created_at = Column(DateTime, default=beijing_now)

    assessment = relationship("Assessment", back_populates="spa_result")


class MusicTrack(Base):
    """五音曲目库"""
    __tablename__ = "music_tracks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    tune = Column(String(20), nullable=False, index=True)  # 徵/角/宫/商/羽
    element = Column(String(10), nullable=False)  # 金木水火土
    organ = Column(String(20), nullable=False)  # 心/肝/脾/肺/肾
    emotion = Column(String(20), nullable=False)  # 喜/怒/思/悲/恐
    effect = Column(String(200), nullable=False)  # 功效
    indication = Column(String(200), nullable=False)  # 适用症状
    level = Column(String(20), default="all")  # 适用等级 low/middle/high/all
    duration = Column(String(20), default="20-30分钟")
    audio_url = Column(String(300), nullable=True)  # 音频URL（演示用）
    cover = Column(String(300), nullable=True)
    description = Column(Text)


class MusicPrescription(Base):
    """音乐处方表"""
    __tablename__ = "music_prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), unique=True, nullable=False)
    pattern_type = Column(String(50))  # single/composite/balanced/stable
    composite_pattern = Column(String(50), nullable=True)  # 复合证型
    main_tune = Column(String(20))  # 主音
    main_track_name = Column(String(100))  # 主曲目名称(冗余存储)
    main_track_id = Column(Integer, ForeignKey("music_tracks.id"))
    aux_tune = Column(String(20), nullable=True)  # 辅音
    aux_track_name = Column(String(100), nullable=True)  # 辅曲目名称
    aux_track_id = Column(Integer, ForeignKey("music_tracks.id"), nullable=True)
    main_weight = Column(Float, default=1.0)  # 主音权重
    aux_weight = Column(Float, default=0.0)  # 辅音权重
    duration = Column(String(50), default="20-30分钟")
    frequency = Column(String(50), default="每日1-2次")
    cycle = Column(String(50), default="4周/疗程")
    notes = Column(Text)  # 注意事项
    logic = Column(Text)  # 干预逻辑
    created_at = Column(DateTime, default=beijing_now)

    assessment = relationship("Assessment", back_populates="prescription")


class ListeningRecord(Base):
    """聆听记录表"""
    __tablename__ = "listening_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    guest_id = Column(String(100), nullable=True, index=True)
    prescription_id = Column(Integer, ForeignKey("music_prescriptions.id"))
    track_id = Column(Integer, ForeignKey("music_tracks.id"))
    duration_minutes = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    listened_at = Column(DateTime, default=beijing_now, index=True)


class Setting(Base):
    """系统设置表 - SPA算法参数可配置"""
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(50), unique=True, nullable=False)
    value = Column(Text, nullable=False)
    description = Column(String(200))


class AuditLog(Base):
    """演算轨迹日志"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), index=True)
    step = Column(String(50))
    detail = Column(Text)
    created_at = Column(DateTime, default=beijing_now)
