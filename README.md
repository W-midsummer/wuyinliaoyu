# 基于同异反SPA模型的中医五志五音疗愈数字化干预系统

国内首款结合**中医正统五志理论**与**赵克勤同异反SPA数学模型**的精准五音疗愈数字化系统。

## 系统架构

```
wuyin-healing/
├── backend/                    # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 入口
│   │   ├── database.py         # SQLite 数据库配置
│   │   ├── models.py           # SQLAlchemy ORM 模型
│   │   ├── schemas.py          # Pydantic 数据验证
│   │   ├── spa_engine.py       # ⭐ SPA 同异反核心算法
│   │   ├── music_matcher.py    # ⭐ 五音配伍算法
│   │   ├── seed_data.py        # 50题 + 20首曲库种子数据
│   │   └── routers/            # 8大模块 API 路由
│   ├── data/                   # SQLite 数据库文件
│   └── requirements.txt
└── frontend/                   # React + TypeScript + Vite 前端
    ├── src/
    │   ├── pages/              # 8大页面组件
    │   ├── components/         # 公共组件（导航、吉祥物、页脚）
    │   ├── api/                # Axios API 封装
    │   ├── types/              # TypeScript 类型
    │   └── utils/              # 工具函数
    └── package.json
```

## 核心算法 - SPA 同异反集对分析

### 五级Likert量表同异反赋值
| 分数 | 同值a | 异值b | 反值c |
|------|------|------|------|
| 1 (非常不符合) | 1.00 | 0.00 | 0.00 |
| 2 (比较不符合) | 0.75 | 0.25 | 0.00 |
| 3 (难以确定) | 0.50 | 0.50 | 0.00 |
| 4 (比较符合) | 0.25 | 0.50 | 0.25 |
| 5 (非常符合) | 0.00 | 0.25 | 0.75 |

### 核心公式
- **三元联系数**: U = ā + b̄i + c̄j (j = -1)
- **态势度**: S = ā / (c̄ + 0.001)
- **四级分级**:
  - S ≥ 5 → 稳态平和 (养护巩固)
  - 2 ≤ S < 5 → 轻度失衡 (调和型)
  - 1 ≤ S < 2 → 中度失调 (补泻兼施)
  - S < 1 → 重度偏颇 (专项清泻/峻补)

## 八大核心模块

1. **首页·系统总览** - 核心理论、吉祥物、八大模块导航
2. **标准化测评** - 50题五维度问卷，自动校验
3. **SPA数理分析** - 雷达图/柱状图/饼图可视化
4. **智能五音干预** - 五行生克配伍，20首曲库
5. **个人健康档案** - 历次测评 + 趋势曲线
6. **科研数据管理** - 脱敏数据 + 统计图表 + 批量导出
7. **学术智库** - 理论文章 + GB/T 7714参考文献
8. **后台管理** - 曲库/题目/参数/用户管理

## 启动方式

### 后端 (端口 8000)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 前端 (端口 5173)
```bash
cd frontend
npm install
npm run dev
```

### 访问
- 前端首页: http://localhost:5173/
- 后端API: http://localhost:8000/
- API文档: http://localhost:8000/docs

## 数据库自动初始化

首次启动后端时自动：
- 创建 SQLite 数据表
- 录入 50 道测评题目
- 录入 20 首五音曲目
- 录入 12 项系统设置参数
- 创建 admin 默认账号

## 测试账号

数据库初始化时默认创建 `admin` 账号。

## 数据导出

- **PDF学术版**: `/api/archive/export/pdf/{assessment_id}`
- **Excel科研版**: `/api/archive/export/excel/{assessment_id}` 或 `/api/research/export/all`

## 技术栈

- **前端**: React 18 + TypeScript + Vite + Tailwind CSS + ECharts + Axios
- **后端**: Python 3.13 + FastAPI + SQLAlchemy + SQLite + Pydantic
- **核心算法**: 赵克勤同异反集对分析 (SPA) 数学模型

## 学术引用

本系统严格遵循 GB/T 7714 国标参考文献格式，详见 `/api/knowledge/references`。
