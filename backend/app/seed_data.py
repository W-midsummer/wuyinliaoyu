"""
种子数据：50道问卷 + 五音曲库 + 算法配置
"""
from sqlalchemy.orm import Session
from .models import Question, MusicTrack, Setting


# 50道测评题目（严格按文档）
QUESTIONS = [
    # 维度一：喜志(心神愉悦)
    {"dim": "xi", "seq": 1, "content": "日常生活中，我常常心情轻松、面带笑意。"},
    {"dim": "xi", "seq": 2, "content": "我能感受到生活的乐趣，对日常事物保有积极热忱。"},
    {"dim": "xi", "seq": 3, "content": "我多数时候精力充沛，身心状态舒展良好。"},
    {"dim": "xi", "seq": 4, "content": "平日里我内心平和安稳，时常感到满足踏实。"},
    {"dim": "xi", "seq": 5, "content": "我能够清晰认知自我，拥有稳定的自信心。"},
    {"dim": "xi", "seq": 6, "content": "我有着清晰的生活目标，心态积极向上。"},
    {"dim": "xi", "seq": 7, "content": "遇到不顺心的事，我能快速释怀，积极展望未来。"},
    {"dim": "xi", "seq": 8, "content": "我接纳自己的外在样貌，对自身整体状态较为满意。"},
    {"dim": "xi", "seq": 9, "content": "面对生活变动，我能保持乐观，不易消极内耗。"},
    {"dim": "xi", "seq": 10, "content": "我可以客观认知自身优缺点，心态通透豁达。"},
    # 维度二：怒志(肝气郁结)
    {"dim": "nu", "seq": 1, "content": "我容易因琐事烦躁，情绪易被激怒。"},
    {"dim": "nu", "seq": 2, "content": "遭到他人批评指正时，我会心生不悦、产生抵触。"},
    {"dim": "nu", "seq": 3, "content": "情绪激动时，我难以自控，容易出现冲动失态的表现。"},
    {"dim": "nu", "seq": 4, "content": "我时常觉得诸事不顺，容易心生烦闷与怨怼。"},
    {"dim": "nu", "seq": 5, "content": "无明显缘由时，我也会突然心绪躁动、情绪激动。"},
    {"dim": "nu", "seq": 6, "content": "我对他人言行较为敏感，容易对他人严苛不满。"},
    {"dim": "nu", "seq": 7, "content": "生活计划被突发事务打乱时，我会明显恼怒不适。"},
    {"dim": "nu", "seq": 8, "content": "环境嘈杂或琐事干扰，很容易引发我的烦躁情绪。"},
    {"dim": "nu", "seq": 9, "content": "情绪压抑时，我会产生发泄、破坏的冲动想法。"},
    {"dim": "nu", "seq": 10, "content": "与人交往时，我容易发生争执，难以平和包容。"},
    # 维度三：思志(心神郁结)
    {"dim": "si", "seq": 1, "content": "我脑海中反复出现各类杂念，难以自主摆脱。"},
    {"dim": "si", "seq": 2, "content": "我常因思虑过多，出现入睡困难或夜间易醒的情况。"},
    {"dim": "si", "seq": 3, "content": "我常常过度担忧自身健康，无端担心患病。"},
    {"dim": "si", "seq": 4, "content": "我常会为未发生的、不现实的事情过度焦虑担忧。"},
    {"dim": "si", "seq": 5, "content": "我内心常有愧疚不安，担心过往的问题被他人知晓。"},
    {"dim": "si", "seq": 6, "content": "面对生活选择，我常感到迷茫，无法掌控自身方向。"},
    {"dim": "si", "seq": 7, "content": "我容易陷入过度思虑，被细碎琐事困扰、持续内耗。"},
    {"dim": "si", "seq": 8, "content": "遭遇困惑时，我会借助占卜测算，焦虑未来运势。"},
    {"dim": "si", "seq": 9, "content": "我总觉得有人在暗中关注、留意自己的一言一行。"},
    {"dim": "si", "seq": 10, "content": "我对他人言行过度多疑，反复揣测、难以安心。"},
    # 维度四：悲志(肺气亏虚)
    {"dim": "bei", "seq": 1, "content": "我内心敏感脆弱，容易莫名伤感、想要落泪。"},
    {"dim": "bei", "seq": 2, "content": "我时常心情苦闷，对以往喜爱的事物逐渐失去兴趣。"},
    {"dim": "bei", "seq": 3, "content": "我对未来较为消极，时常觉得前路迷茫、毫无希望。"},
    {"dim": "bei", "seq": 4, "content": "我常常自我否定，认为自身能力不足、缺乏价值。"},
    {"dim": "bei", "seq": 5, "content": "我看待事物习惯悲观，遇事总会优先往坏处设想。"},
    {"dim": "bei", "seq": 6, "content": "我常自我苛责，认为自己的表现让身边人失望。"},
    {"dim": "bei", "seq": 7, "content": "我时常觉得生活不公，内心积攒诸多委屈与压抑。"},
    {"dim": "bei", "seq": 8, "content": "我常常感到孤独无助，难以感受到他人的关爱与善意。"},
    {"dim": "bei", "seq": 9, "content": "我时常产生自卑心理，觉得自己各方面不如他人。"},
    {"dim": "bei", "seq": 10, "content": "遭遇挫折时，我只会归咎自身，陷入持续的低落内耗。"},
    # 维度五：恐志(肾气不固)
    {"dim": "kong", "seq": 1, "content": "我遇事容易紧张，很难保持从容镇定的状态。"},
    {"dim": "kong", "seq": 2, "content": "我长期缺乏安全感，内心常处于戒备、不安的状态。"},
    {"dim": "kong", "seq": 3, "content": "无明显诱因时，我也会突然心慌心悸、心生恐惧。"},
    {"dim": "kong", "seq": 4, "content": "面对黑暗环境，我会心生畏惧、倍感不安。"},
    {"dim": "kong", "seq": 5, "content": "身处空旷场地或陌生街道，我会紧张惶恐、难以适应。"},
    {"dim": "kong", "seq": 6, "content": "我害怕独自外出，独处户外环境会心生不安。"},
    {"dim": "kong", "seq": 7, "content": "因内心胆怯，我会刻意回避各类集体与社交活动。"},
    {"dim": "kong", "seq": 8, "content": "置身人多的公共场合，我会身心紧绷、极度不自在。"},
    {"dim": "kong", "seq": 9, "content": "夜间惊醒后，我常会莫名恐慌，担心祸事发生。"},
    {"dim": "kong", "seq": 10, "content": "我内心时常惶恐不安，容易莫名产生惴惴不安的惊惧感。"},
]

DIM_NAME_MAP = {"xi": "喜", "nu": "怒", "si": "思", "bei": "悲", "kong": "恐"}

# 五音曲库
MUSIC_TRACKS = [
    # 徵音 - 火 - 心 - 喜
    {"name": "步步高", "tune": "徵", "element": "火", "organ": "心", "emotion": "喜",
     "effect": "补益心气、振奋心神", "indication": "喜志亏虚、心气不足、情志低沉",
     "level": "low", "description": "节奏明快热烈，属火入心，振奋心气、充盈积极情绪"},
    {"name": "紫竹调", "tune": "徵", "element": "火", "organ": "心", "emotion": "喜",
     "effect": "温养心脉、宁神定志", "indication": "心气亏虚、心神失养",
     "level": "low", "description": "旋律温润有序，双向调节心气亏虚与心气涣散"},
    {"name": "阳春白雪·徵调节选", "tune": "徵", "element": "火", "organ": "心", "emotion": "喜",
     "effect": "调和心脉、平稳情绪", "indication": "喜志中分、情志失衡",
     "level": "middle", "description": "兼顾情志舒展与心神安定"},
    {"name": "山居秋暝", "tune": "徵", "element": "火", "organ": "心", "emotion": "喜",
     "effect": "宁心敛神、平复浮躁", "indication": "喜志过亢、心气涣散、浮躁不宁",
     "level": "high", "description": "徵调慢板，配伍羽音制衡，防止心气耗散"},
    # 角音 - 木 - 肝 - 怒
    {"name": "鹧鸪飞", "tune": "角", "element": "木", "organ": "肝", "emotion": "怒",
     "effect": "疏肝泻火、疏泄躁怒", "indication": "怒志亢盛、肝气郁结、易怒冲动",
     "level": "high", "description": "曲调条达生发，疏解气机郁火"},
    {"name": "春风得意", "tune": "角", "element": "木", "organ": "肝", "emotion": "怒",
     "effect": "疏肝解郁、调畅气机", "indication": "肝郁气滞、情志亢逆",
     "level": "high", "description": "降低神经兴奋性与敌对冲动性"},
    {"name": "胡笳十八拍", "tune": "角", "element": "木", "organ": "肝", "emotion": "怒",
     "effect": "调肝理气、平衡情绪", "indication": "怒志中分、情绪敏感",
     "level": "middle", "description": "木金制衡，兼顾疏肝与柔肝"},
    {"name": "青竹翠影", "tune": "角", "element": "木", "organ": "肝", "emotion": "怒",
     "effect": "生发肝气、舒展情志", "indication": "怒志低分、情志压抑",
     "level": "low", "description": "舒缓角音，改善情志压抑、气机不畅"},
    # 宫音 - 土 - 脾 - 思
    {"name": "春江花月夜", "tune": "宫", "element": "土", "organ": "脾", "emotion": "思",
     "effect": "健脾安神、止思除郁", "indication": "思虑过盛、强迫思虑、夜间失眠",
     "level": "high", "description": "曲调浑厚平和，抑制过度思虑反刍"},
    {"name": "平沙落雁", "tune": "宫", "element": "土", "organ": "脾", "emotion": "思",
     "effect": "健脾理气、宁心定志", "indication": "思虑过度、心神郁结",
     "level": "high", "description": "健脾止思、破除内耗"},
    {"name": "秋夜梧桐", "tune": "宫", "element": "土", "organ": "脾", "emotion": "思",
     "effect": "调和脾胃、梳理心神", "indication": "思志中分、情绪纠结",
     "level": "middle", "description": "改善情绪纠结、人际多疑"},
    {"name": "黍离", "tune": "宫", "element": "土", "organ": "脾", "emotion": "思",
     "effect": "补益中气、凝神定志", "indication": "心神涣散、专注力不足",
     "level": "low", "description": "提升专注力与情绪稳定性"},
    # 商音 - 金 - 肺 - 悲
    {"name": "将军令", "tune": "商", "element": "金", "organ": "肺", "emotion": "悲",
     "effect": "宣肺开郁、提振情志", "indication": "悲志消沉、抑郁悲观",
     "level": "high", "description": "升发气机、改善悲观无望感"},
    {"name": "金蛇狂舞", "tune": "商", "element": "金", "organ": "肺", "emotion": "悲",
     "effect": "宣肺解郁、升发气机", "indication": "悲志消沉、气机郁闭",
     "level": "high", "description": "节选段落，破除情志压抑闭锁"},
    {"name": "白雪", "tune": "商", "element": "金", "organ": "肺", "emotion": "悲",
     "effect": "清肃肺气、舒缓情绪", "indication": "悲志中分、情志压抑",
     "level": "middle", "description": "化解内心委屈压抑、孤独低落"},
    {"name": "荷塘月色", "tune": "商", "element": "金", "organ": "肺", "emotion": "悲",
     "effect": "收敛肺气、稳定心境", "indication": "肺气不敛、情绪浮动",
     "level": "low", "description": "温润商音，平复情绪浮动"},
    # 羽音 - 水 - 肾 - 恐
    {"name": "流水", "tune": "羽", "element": "水", "organ": "肾", "emotion": "恐",
     "effect": "滋肾固神、平复惊怯", "indication": "恐志惊恐、心慌恐惧、夜间惊悸",
     "level": "high", "description": "降低杏仁核恐惧反应活性"},
    {"name": "渔舟唱晚", "tune": "羽", "element": "水", "organ": "肾", "emotion": "恐",
     "effect": "滋肾安神、缓解惊恐", "indication": "惊恐不安、社交紧张",
     "level": "high", "description": "曲调清幽柔和，改善自主神经敏感"},
    {"name": "寒江残雪", "tune": "羽", "element": "水", "organ": "肾", "emotion": "恐",
     "effect": "补肾安神、稳固情志", "indication": "恐志中分、心神不宁",
     "level": "middle", "description": "改善持续性不安全感"},
    {"name": "平湖秋月", "tune": "羽", "element": "水", "organ": "肾", "emotion": "恐",
     "effect": "潜阳固肾、收敛心神", "indication": "恐志低分、肾气浮越",
     "level": "low", "description": "稳固情志定力"},
]

# 系统设置
SETTINGS = [
    {"key": "spa_stable_threshold", "value": "5", "description": "稳态平和S值阈值"},
    {"key": "spa_mild_threshold", "value": "2", "description": "轻度失衡S值阈值"},
    {"key": "spa_moderate_threshold", "value": "1", "description": "中度失调S值阈值"},
    {"key": "score_1_abc", "value": "1.00,0.00,0.00", "description": "1分同异反赋值"},
    {"key": "score_2_abc", "value": "0.75,0.25,0.00", "description": "2分同异反赋值"},
    {"key": "score_3_abc", "value": "0.50,0.50,0.00", "description": "3分同异反赋值"},
    {"key": "score_4_abc", "value": "0.25,0.50,0.25", "description": "4分同异反赋值"},
    {"key": "score_5_abc", "value": "0.00,0.25,0.75", "description": "5分同异反赋值"},
    {"key": "default_duration", "value": "20-30分钟", "description": "默认聆听时长"},
    {"key": "default_cycle", "value": "4周/疗程", "description": "默认干预周期"},
    {"key": "system_version", "value": "1.0.0", "description": "系统版本"},
    {"key": "model_author", "value": "赵克勤 同异反集对分析(SPA)", "description": "核心算法署名"},
]


def init_seed_data(db: Session):
    """初始化种子数据"""
    # 题目
    if db.query(Question).count() == 0:
        for q in QUESTIONS:
            db.add(Question(
                dimension=q["dim"],
                dimension_name=DIM_NAME_MAP[q["dim"]],
                sequence=q["seq"],
                content=q["content"]
            ))
        db.commit()

    # 曲库
    if db.query(MusicTrack).count() == 0:
        for t in MUSIC_TRACKS:
            db.add(MusicTrack(**t, duration="20-30分钟"))
        db.commit()

    # 系统设置
    if db.query(Setting).count() == 0:
        for s in SETTINGS:
            db.add(Setting(**s))
        db.commit()

    # 默认管理员账号
    from .models import User
    from .auth_utils import hash_password
    if not db.query(User).filter_by(username="admin").first():
        db.add(User(username="admin", nickname="系统管理员", role="admin", password_hash=hash_password("admin123")))
        db.commit()
