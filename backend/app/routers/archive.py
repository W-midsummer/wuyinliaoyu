"""
个人档案模块路由 - 历次测评、SPA趋势、报告导出
"""
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import io

from ..database import get_db
from ..models import Assessment, SPAResult, MusicPrescription, MusicTrack
from ..spa_engine import DIMENSIONS, DIMENSION_NAMES

router = APIRouter(prefix="/api/archive", tags=["个人档案"])

try:
    from openpyxl import Workbook
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    HAS_REPORTLAB = True

    # 注册中文字体（支持Win/macOS/Linux）
    import os as _os
    _CHINESE_FONT_REGISTERED = False
    _CHINESE_FONT_NAME = "Helvetica"
    _font_candidates = [
        ("SimHei", r"C:\Windows\Fonts\simhei.ttf"),
        ("SimSun", r"C:\Windows\Fonts\simsun.ttc"),
        ("MicrosoftYaHei", r"C:\Windows\Fonts\msyh.ttc"),
        ("SimKai", r"C:\Windows\Fonts\simkai.ttf"),
        # macOS
        ("PingFang", "/System/Library/Fonts/PingFang.ttc"),
        ("Heiti", "/System/Library/Fonts/STHeiti Medium.ttc"),
        # Linux
        ("WenQuanYi", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
        ("NotoSansCJK", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ]
    for _name, _path in _font_candidates:
        if _os.path.exists(_path):
            try:
                pdfmetrics.registerFont(TTFont(_name, _path))
                _CHINESE_FONT_NAME = _name
                _CHINESE_FONT_REGISTERED = True
                break
            except Exception:
                continue

    # 强制所有ParagraphStyle使用中文字体
    if _CHINESE_FONT_REGISTERED:
        _orig_getSampleStyleSheet = getSampleStyleSheet
        def _patched_getSampleStyleSheet():
            styles = _orig_getSampleStyleSheet()
            for _sname in styles.byName:
                _s = styles.byName[_sname]
                _s.fontName = _CHINESE_FONT_NAME
                if hasattr(_s, 'bulletFontName'):
                    _s.bulletFontName = _CHINESE_FONT_NAME
            return styles
        getSampleStyleSheet = _patched_getSampleStyleSheet

        # 包一层 Table.setStyle：自动注入 FONTNAME 解决表格中文方块
        from reportlab.platypus.tables import Table as _OrigTable
        _orig_setStyle = _OrigTable.setStyle
        def _patched_setStyle(self, tblstyle):
            # 检查是否已有 FONTNAME，没有则注入
            cmds = list(tblstyle.getCommands())
            has_font = any(cmd[0] == 'FONTNAME' for cmd in cmds if isinstance(cmd, tuple) and len(cmd) >= 1)
            if not has_font:
                from reportlab.platypus.tables import TableStyle as _TS
                tblstyle = _TS([
                    ('FONTNAME', (0, 0), (-1, -1), _CHINESE_FONT_NAME)
                ] + cmds)
            return _orig_setStyle(self, tblstyle)
        _OrigTable.setStyle = _patched_setStyle
except ImportError:
    HAS_REPORTLAB = False


@router.get("/list")
def list_assessments(
    user_id: Optional[int] = None,
    guest_id: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取个人历史测评列表"""
    q = db.query(Assessment).filter(Assessment.is_valid == True)
    if user_id:
        q = q.filter(Assessment.user_id == user_id)
    elif guest_id:
        q = q.filter(Assessment.guest_id == guest_id)
    assessments = q.order_by(Assessment.created_at.desc()).limit(limit).all()

    result = []
    for a in assessments:
        spa = db.query(SPAResult).filter_by(assessment_id=a.id).first()
        result.append({
            "id": a.id,
            "created_at": a.created_at.isoformat() if a.created_at else None,
            "primary_emotion": spa.primary_emotion if spa else None,
            "composite_pattern": spa.composite_pattern if spa else None,
            "S_values": {d: getattr(spa, f"{d}_S") for d in DIMENSIONS} if spa else None
        })
    return {"code": 0, "data": result}


@router.get("/trend")
def get_trend(
    user_id: Optional[int] = None,
    guest_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取情志动态变化曲线数据"""
    q = db.query(Assessment).filter(Assessment.is_valid == True)
    if user_id:
        q = q.filter(Assessment.user_id == user_id)
    elif guest_id:
        q = q.filter(Assessment.guest_id == guest_id)
    assessments = q.order_by(Assessment.created_at.asc()).all()

    trend = {
        "dates": [],
        "S_values": {d: [] for d in DIMENSIONS},
        "primary_emotions": []
    }
    for a in assessments:
        spa = db.query(SPAResult).filter_by(assessment_id=a.id).first()
        if not spa:
            continue
        trend["dates"].append(a.created_at.strftime("%Y-%m-%d") if a.created_at else "")
        for d in DIMENSIONS:
            trend["S_values"][d].append(round(getattr(spa, f"{d}_S"), 2))
        trend["primary_emotions"].append(spa.primary_emotion)
    return {"code": 0, "data": trend}


@router.get("/export/excel/{assessment_id}")
def export_excel(assessment_id: int, db: Session = Depends(get_db)):
    """导出Excel标准化数据集（科研用）"""
    if not HAS_OPENPYXL:
        raise HTTPException(status_code=500, detail="openpyxl未安装")

    a = db.query(Assessment).filter_by(id=assessment_id).first()
    spa = db.query(SPAResult).filter_by(assessment_id=assessment_id).first()
    p = db.query(MusicPrescription).filter_by(assessment_id=assessment_id).first()
    if not a or not spa:
        raise HTTPException(status_code=404, detail="数据不存在")

    wb = Workbook()
    ws = wb.active
    ws.title = "SPA五志测评数据"

    # 表头
    headers = [
        "测评ID", "时间", "原始答案(50题)",
        "喜志a", "喜志b", "喜志c", "喜志S", "喜志等级",
        "怒志a", "怒志b", "怒志c", "怒志S", "怒志等级",
        "思志a", "思志b", "思志c", "思志S", "思志等级",
        "悲志a", "悲志b", "悲志c", "悲志S", "悲志等级",
        "恐志a", "恐志b", "恐志c", "恐志S", "恐志等级",
        "核心情志", "兼夹情志", "复合证型",
        "主音", "主曲目", "辅音", "辅曲目", "干预频次", "干预周期"
    ]
    ws.append(headers)

    row = [assessment_id, a.created_at.strftime("%Y-%m-%d %H:%M:%S") if a.created_at else "",
           ",".join(map(str, a.answers))]
    for d in DIMENSIONS:
        row.extend([
            getattr(spa, f"{d}_a"),
            getattr(spa, f"{d}_b"),
            getattr(spa, f"{d}_c"),
            getattr(spa, f"{d}_S"),
            getattr(spa, f"{d}_level")
        ])
    row.extend([
        spa.primary_emotion, spa.secondary_emotion, spa.composite_pattern or ""
    ])
    if p:
        row.extend([p.main_tune or "", p.main_track_name or "",
                    p.aux_tune or "", p.aux_track_name or "",
                    p.frequency, p.cycle])
    ws.append(row)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=assessment_{assessment_id}.xlsx"}
    )


@router.get("/export/pdf/{assessment_id}")
def export_pdf(assessment_id: int, db: Session = Depends(get_db)):
    """导出个人报告PDF（学术版）"""
    if not HAS_REPORTLAB:
        raise HTTPException(status_code=500, detail="reportlab未安装")

    a = db.query(Assessment).filter_by(id=assessment_id).first()
    spa = db.query(SPAResult).filter_by(assessment_id=assessment_id).first()
    p = db.query(MusicPrescription).filter_by(assessment_id=assessment_id).first()
    if not a or not spa:
        raise HTTPException(status_code=404, detail="数据不存在")

    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # 标题
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=20, spaceAfter=20)
    elements.append(Paragraph("五志情志数理测评报告", title_style))
    elements.append(Paragraph(f"测评ID: {assessment_id} | 时间: {a.created_at.strftime('%Y-%m-%d %H:%M') if a.created_at else ''}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # SPA结果表
    elements.append(Paragraph("一、SPA同异反分析结果", styles['Heading2']))
    data = [["维度", "同值a", "异值b", "反值c", "态势度S", "失衡等级"]]
    for d in DIMENSIONS:
        data.append([
            DIMENSION_NAMES[d],
            f"{getattr(spa, f'{d}_a'):.3f}",
            f"{getattr(spa, f'{d}_b'):.3f}",
            f"{getattr(spa, f'{d}_c'):.3f}",
            f"{getattr(spa, f'{d}_S'):.4f}",
            getattr(spa, f"{d}_level")
        ])
    t = Table(data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5276')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 0), (-1, -1), _CHINESE_FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 12))

    # 主次情志
    elements.append(Paragraph("二、辨证分析", styles['Heading2']))
    elements.append(Paragraph(f"核心失调情志: {DIMENSION_NAMES.get(spa.primary_emotion, '-')}", styles['Normal']))
    elements.append(Paragraph(f"兼夹情志: {DIMENSION_NAMES.get(spa.secondary_emotion, '-')}", styles['Normal']))
    if spa.composite_pattern:
        elements.append(Paragraph(f"复合证型: {spa.composite_pattern}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # 音乐处方
    if p:
        elements.append(Paragraph("三、SPA五音疗愈精准干预处方", styles['Heading2']))
        elements.append(Paragraph(f"配伍类型: {p.pattern_type}", styles['Normal']))
        elements.append(Paragraph(f"主音: {p.main_tune} | 主曲目: {p.main_track_name} | 权重: {p.main_weight*100:.0f}%", styles['Normal']))
        if p.aux_tune:
            elements.append(Paragraph(f"辅音: {p.aux_tune} | 辅曲目: {p.aux_track_name} | 权重: {p.aux_weight*100:.0f}%", styles['Normal']))
        elements.append(Paragraph(f"聆听时长: {p.duration} | 频次: {p.frequency} | 周期: {p.cycle}", styles['Normal']))
        if p.notes:
            elements.append(Paragraph(f"注意事项: {p.notes}", styles['Normal']))

    elements.append(Spacer(1, 24))
    elements.append(Paragraph("—— 本报告由基于同异反SPA模型的中医五志五音疗愈数字化干预系统生成 ——",
                              ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=1)))

    doc.build(elements)
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{assessment_id}.pdf"}
    )


@router.get("/export/pdf-popular/{assessment_id}")
def export_pdf_popular(assessment_id: int, db: Session = Depends(get_db)):
    """导出个人报告PDF - 大众通俗版（无SPA术语）"""
    if not HAS_REPORTLAB:
        raise HTTPException(status_code=500, detail="reportlab未安装")

    a = db.query(Assessment).filter_by(id=assessment_id).first()
    spa = db.query(SPAResult).filter_by(assessment_id=assessment_id).first()
    p = db.query(MusicPrescription).filter_by(assessment_id=assessment_id).first()
    if not a or not spa:
        raise HTTPException(status_code=404, detail="数据不存在")

    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    elements = []

    # 通俗版标题
    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=24, spaceAfter=10, alignment=1,
                                  textColor=colors.HexColor('#4a8c3f'))
    elements.append(Paragraph("🌿 您的情志疗愈报告", title_style))
    elements.append(Paragraph("基于五音五志理论 · 个人专属解读",
                              ParagraphStyle('Sub', parent=styles['Normal'],
                                             fontSize=11, alignment=1,
                                             textColor=colors.HexColor('#7a7a7a'))))
    elements.append(Spacer(1, 18))

    # 第一部分：您的情志状态
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'],
                              fontSize=15, textColor=colors.HexColor('#4a8c3f'),
                              spaceBefore=10, spaceAfter=8)
    elements.append(Paragraph("一、您的情志状态", h2_style))

    primary_dim = DIMENSION_NAMES.get(spa.primary_emotion, '-')
    primary_level = getattr(spa, f"{spa.primary_emotion}_level", '-')

    state_text = {
        "稳态平和": "恭喜您！您的情绪状态非常健康，情志调和，气机顺畅。",
        "轻度失衡": "您当前有轻微的情志波动，建议适当调理以恢复平衡。",
        "中度失调": "您的情志偏颇较为明显，建议按疗程持续干预。",
        "重度偏颇": "您的情志失衡较为严重，强烈建议进行系统化音乐干预。"
    }.get(primary_level, "")

    state_color = {
        "稳态平和": "#7FB069", "轻度失衡": "#E6B85C",
        "中度失调": "#E07A5F", "重度偏颇": "#C0392B"
    }.get(primary_level, "#7a7a7a")

    p_state = ParagraphStyle('State', parent=styles['Normal'], fontSize=13, leading=22)
    elements.append(Paragraph(f"<b>主要情志倾向：{primary_dim}志</b>", p_state))
    elements.append(Paragraph(f"<b>当前状态：<font color='{state_color}'>{primary_level}</font></b>", p_state))
    elements.append(Paragraph(state_text, p_state))
    elements.append(Spacer(1, 12))

    # 五情志雷达总结
    elements.append(Paragraph("二、五情志分布概览", h2_style))
    data = [["情志", "对应脏腑", "对应音律", "状态", "建议"]]
    dim_advice = {
        "喜志": ("心", "徵", "保持愉悦心情，规律作息"),
        "怒志": ("肝", "角", "疏肝解郁，避免烦躁"),
        "思志": ("脾", "宫", "健脾宁神，停止反刍"),
        "悲志": ("肺", "商", "宣肺开郁，提振情志"),
        "恐志": ("肾", "羽", "滋肾固神，平复惊怯"),
    }
    for d in DIMENSIONS:
        dname = DIMENSION_NAMES[d]
        organ, tune, advice = dim_advice.get(dname, ("-", "-", ""))
        level = getattr(spa, f"{d}_level")
        data.append([dname, organ, f"{tune}音", level, advice])
    t = Table(data, colWidths=[2*cm, 2*cm, 2*cm, 3*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a8c3f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 0), (-1, -1), _CHINESE_FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 18))

    # 音乐处方
    if p:
        elements.append(Paragraph("三、您的专属五音疗愈方案", h2_style))
        p_presc = ParagraphStyle('P', parent=styles['Normal'], fontSize=12, leading=22)
        elements.append(Paragraph(f"🎵 <b>推荐主音：{p.main_tune}音</b>（《{p.main_track_name or ''}》）", p_presc))
        if p.aux_tune:
            elements.append(Paragraph(f"🎵 <b>配伍辅音：{p.aux_tune}音</b>（《{p.aux_track_name or ''}》）", p_presc))
        elements.append(Paragraph(f"⏱️ <b>聆听建议：</b>每次{p.duration}，{p.frequency}", p_presc))
        elements.append(Paragraph(f"📅 <b>疗程：</b>{p.cycle}", p_presc))
        if p.notes:
            elements.append(Paragraph(f"💡 <b>温馨提示：</b>{p.notes}", p_presc))
        elements.append(Spacer(1, 18))

    # 第四部分：给您的建议
    elements.append(Paragraph("四、给您的建议", h2_style))
    advice_text = {
        "稳态平和": "继续保持健康的生活方式与情志调养，间歇性聆听五音巩固情志稳态。",
        "轻度失衡": "按推荐方案每日聆听1次，4周后建议复测评估效果。",
        "中度失调": "建议按疗程坚持每日1-2次聆听，配合适度运动与规律作息。",
        "重度偏颇": "建议进行系统化4周疗程干预，期间密切关注情志变化，必要时寻求专业医师指导。"
    }.get(primary_level, "")
    elements.append(Paragraph(advice_text, p_presc))
    elements.append(Spacer(1, 24))

    # 落款
    elements.append(Paragraph(
        f"报告生成时间：{a.created_at.strftime('%Y-%m-%d %H:%M') if a.created_at else ''}",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9,
                       textColor=colors.grey, alignment=2)))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "—— 五音疗愈系统 · 让身心回归和谐 ——",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=10,
                       textColor=colors.HexColor('#4a8c3f'), alignment=1)))

    doc.build(elements)
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=wuyin_popular_{assessment_id}.pdf"}
    )


@router.get("/export/prescription-pdf/{assessment_id}")
def export_prescription_pdf(assessment_id: int, db: Session = Depends(get_db)):
    """导出五音疗愈精准干预处方报告PDF（独立处方报告）"""
    if not HAS_REPORTLAB:
        raise HTTPException(status_code=500, detail="reportlab未安装")

    a = db.query(Assessment).filter_by(id=assessment_id).first()
    spa = db.query(SPAResult).filter_by(assessment_id=assessment_id).first()
    p = db.query(MusicPrescription).filter_by(assessment_id=assessment_id).first()
    if not a or not spa or not p:
        raise HTTPException(status_code=404, detail="处方数据不存在")

    # 加载曲目详情
    main_track = db.query(MusicTrack).filter_by(id=p.main_track_id).first() if p.main_track_id else None
    aux_track = db.query(MusicTrack).filter_by(id=p.aux_track_id).first() if p.aux_track_id else None

    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=22, spaceAfter=10, alignment=1,
                                  textColor=colors.HexColor('#1a5276'))
    elements.append(Paragraph("🎵 SPA 五音疗愈精准干预处方", title_style))
    elements.append(Paragraph("基于赵克勤同异反集对分析模型 · 数理辨证施乐",
                              ParagraphStyle('Sub', parent=styles['Normal'],
                                             fontSize=11, alignment=1,
                                             textColor=colors.grey)))
    elements.append(Spacer(1, 16))

    # 患者信息
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'],
                              fontSize=14, textColor=colors.HexColor('#1a5276'),
                              spaceBefore=8, spaceAfter=6)
    p_normal = ParagraphStyle('P', parent=styles['Normal'], fontSize=11, leading=20)

    elements.append(Paragraph("一、基本信息", h2_style))
    info_data = [
        ["处方编号", f"P{assessment_id:05d}", "开方时间", a.created_at.strftime('%Y-%m-%d %H:%M') if a.created_at else '-'],
        ["配伍类型", p.pattern_type, "复合证型", p.composite_pattern or '单维度'],
    ]
    t = Table(info_data, colWidths=[3*cm, 5*cm, 3*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f7e8')),
        ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#f0f7e8')),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 14))

    # 二、数理辨证结果
    elements.append(Paragraph("二、数理辨证结果", h2_style))
    spa_data = [["维度", "同值a", "异值b", "反值c", "态势度S", "失衡等级"]]
    for d in DIMENSIONS:
        spa_data.append([
            DIMENSION_NAMES[d],
            f"{getattr(spa, f'{d}_a'):.3f}",
            f"{getattr(spa, f'{d}_b'):.3f}",
            f"{getattr(spa, f'{d}_c'):.3f}",
            f"{getattr(spa, f'{d}_S'):.4f}",
            getattr(spa, f"{d}_level")
        ])
    t = Table(spa_data, colWidths=[2*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 3*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5276')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(
        f"<b>核心失调情志：</b>{DIMENSION_NAMES.get(spa.primary_emotion, '-')}志　"
        f"<b>兼夹情志：</b>{DIMENSION_NAMES.get(spa.secondary_emotion, '-')}志",
        p_normal))
    if spa.composite_pattern:
        elements.append(Paragraph(
            f"<b>复合证型：</b><font color='#C0392B'>{spa.composite_pattern}</font>",
            p_normal))
    elements.append(Spacer(1, 14))

    # 三、五音配伍方案
    elements.append(Paragraph("三、五音配伍方案", h2_style))
    presc_data = [["角色", "音律", "曲目", "五行", "脏腑", "权重"]]
    if main_track:
        presc_data.append([
            "主音（治本）", p.main_tune, main_track.name,
            main_track.element, main_track.organ, f"{p.main_weight*100:.0f}%"
        ])
    if aux_track:
        presc_data.append([
            "辅音（治标）", p.aux_tune, aux_track.name,
            aux_track.element, aux_track.organ, f"{p.aux_weight*100:.0f}%"
        ])
    t = Table(presc_data, colWidths=[3*cm, 1.5*cm, 3*cm, 1.5*cm, 1.5*cm, 1.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a8c3f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 14))

    # 四、干预执行方案
    elements.append(Paragraph("四、干预执行方案", h2_style))
    exec_data = [
        ["聆听时长", p.duration, "聆听频次", p.frequency],
        ["疗程周期", p.cycle, "主曲目时长", main_track.duration if main_track else '-'],
    ]
    t = Table(exec_data, colWidths=[3*cm, 5*cm, 3*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f7e8')),
        ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#f0f7e8')),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 14))

    # 曲目详情
    if main_track:
        elements.append(Paragraph("五、主曲目详情", h2_style))
        elements.append(Paragraph(f"<b>《{main_track.name}》</b>（{main_track.tune}音 · {main_track.element} · {main_track.organ}）",
                                   p_normal))
        elements.append(Paragraph(f"<b>功效：</b>{main_track.effect}", p_normal))
        elements.append(Paragraph(f"<b>适用：</b>{main_track.indication}", p_normal))
        if main_track.description:
            elements.append(Paragraph(f"<b>简介：</b>{main_track.description}", p_normal))
        elements.append(Spacer(1, 10))
    if aux_track:
        elements.append(Paragraph("六、辅曲目详情", h2_style))
        elements.append(Paragraph(f"<b>《{aux_track.name}》</b>（{aux_track.tune}音 · {aux_track.element} · {aux_track.organ}）",
                                   p_normal))
        elements.append(Paragraph(f"<b>功效：</b>{aux_track.effect}", p_normal))
        elements.append(Paragraph(f"<b>适用：</b>{aux_track.indication}", p_normal))
        if aux_track.description:
            elements.append(Paragraph(f"<b>简介：</b>{aux_track.description}", p_normal))
        elements.append(Spacer(1, 10))

    # 注意事项
    elements.append(Paragraph("七、注意事项", h2_style))
    if p.notes:
        elements.append(Paragraph(f"• {p.notes}", p_normal))
    elements.append(Paragraph("• 聆听环境请保持安静避光，避免嘈杂干扰", p_normal))
    elements.append(Paragraph("• 建议坐姿或平卧，身心放松，保障声波共振调节效果", p_normal))
    elements.append(Paragraph("• 每完成1个疗程（4周），建议复测评估干预效果", p_normal))
    elements.append(Paragraph("• 如有严重情志困扰，请同时寻求专业医师指导", p_normal))
    elements.append(Spacer(1, 18))

    # 学术引用
    elements.append(Paragraph("—— 基于《黄帝内经》五志-五脏-五音理论与赵克勤同异反集对分析(SPA)模型 ——",
                              ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8,
                                             textColor=colors.grey, alignment=1)))

    doc.build(elements)
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=prescription_{assessment_id}.pdf"}
    )
