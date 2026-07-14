"""
Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============= 测评相关 =============
class QuestionOut(BaseModel):
    id: int
    dimension: str
    dimension_name: str
    sequence: int
    content: str

    class Config:
        from_attributes = True


class AssessmentSubmit(BaseModel):
    answers: List[int] = Field(..., min_length=50, max_length=50)
    user_id: Optional[int] = None
    guest_id: Optional[str] = None


class DimensionResult(BaseModel):
    name: str
    a: float
    b: float
    c: float
    S: float
    level: str
    raw_score: int
    strategy: str


class SPAResultOut(BaseModel):
    is_valid: bool
    invalid_reason: Optional[str]
    dimensions: Dict[str, DimensionResult]
    primary_emotion: Optional[str]
    secondary_emotion: Optional[str]
    composite_pattern: Optional[str]


class AssessmentOut(BaseModel):
    id: int
    user_id: Optional[int]
    guest_id: Optional[str]
    is_valid: bool
    invalid_reason: Optional[str]
    created_at: datetime
    spa_result: Optional[SPAResultOut]
    prescription_id: Optional[int]

    class Config:
        from_attributes = True


# ============= 处方相关 =============
class MusicTrackOut(BaseModel):
    id: int
    name: str
    tune: str
    element: str
    organ: str
    emotion: str
    effect: str
    indication: str
    level: str
    duration: str
    description: Optional[str]
    audio_url: Optional[str]

    class Config:
        from_attributes = True


class PrescriptionOut(BaseModel):
    id: int
    pattern_type: str
    composite_pattern: Optional[str]
    main_tune: Optional[str]
    main_track_name: Optional[str]
    aux_tune: Optional[str]
    aux_track_name: Optional[str]
    main_weight: float
    aux_weight: float
    duration: str
    frequency: str
    cycle: str
    notes: Optional[str]
    logic: Optional[str]
    created_at: datetime
    main_track: Optional[MusicTrackOut] = None
    aux_track: Optional[MusicTrackOut] = None

    class Config:
        from_attributes = True


# ============= 档案相关 =============
class ArchiveOut(BaseModel):
    assessments: List[AssessmentOut]
    prescriptions: List[PrescriptionOut]
    trend: List[Dict[str, Any]]


# ============= 通用 =============
class ResponseBase(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[Any] = None
