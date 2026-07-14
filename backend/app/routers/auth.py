"""
认证路由 - 注册、登录、获取用户信息
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from ..database import get_db
from ..models import User
from ..auth_utils import (
    hash_password, verify_password, create_access_token,
    get_current_user, security
)

router = APIRouter(prefix="/api/auth", tags=["认证"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    nickname: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class UserInfoOut(BaseModel):
    id: int
    username: str
    nickname: Optional[str]
    role: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """注册新用户"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="用户名已被注册")

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        nickname=payload.nickname or payload.username,
        role="user"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "username": user.username})
    return {
        "code": 0,
        "message": "注册成功",
        "data": {
            "token": token,
            "user": {
                "id": user.id,
                "username": user.username,
                "nickname": user.nickname,
                "role": user.role
            }
        }
    }


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_access_token({"sub": str(user.id), "username": user.username})
    return {
        "code": 0,
        "message": "登录成功",
        "data": {
            "token": token,
            "user": {
                "id": user.id,
                "username": user.username,
                "nickname": user.nickname,
                "role": user.role
            }
        }
    }


@router.get("/me")
def get_me(user: Optional[User] = Depends(get_current_user),
           db: Session = Depends(get_db)):
    """获取当前用户信息（需携带Token）"""
    if not user:
        raise HTTPException(status_code=401, detail="未登录")
    return {
        "code": 0,
        "data": {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
    }
