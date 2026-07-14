"""
FastAPI 主入口
基于同异反SPA模型的中医五志五音疗愈数字化干预系统
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.database import Base, engine, get_db
from app.seed_data import init_seed_data
from app.routers import home, assessment, analysis, intervention, archive, research, knowledge, admin, auth
from sqlalchemy.orm import Session
from fastapi import Depends

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 初始化种子数据
def init_db():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        init_seed_data(db)
    finally:
        db.close()

init_db()

app = FastAPI(
    title="基于同异反SPA模型的中医五志五音疗愈数字化干预系统",
    description="国内首款结合中医正统五志理论与赵克勤同异反SPA数学模型的精准五音疗愈数字化系统",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(home.router)
app.include_router(assessment.router)
app.include_router(analysis.router)
app.include_router(intervention.router)
app.include_router(archive.router)
app.include_router(research.router)
app.include_router(knowledge.router)
app.include_router(admin.router)
app.include_router(auth.router)


@app.get("/")
def root():
    """根路由"""
    return {
        "system": "基于同异反SPA模型的中医五志五音疗愈数字化干预系统",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "modules": [
            "首页 - /api/home/info",
            "测评 - /api/assessment/questions",
            "SPA分析 - /api/analysis/formula",
            "音疗干预 - /api/intervention/tracks",
            "个人档案 - /api/archive/list",
            "科研数据 - /api/research/stats/overview",
            "学术智库 - /api/knowledge/theories",
            "后台管理 - /api/admin/dashboard"
        ]
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
