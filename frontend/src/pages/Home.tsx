import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getHomeInfo, getFeatures } from '../api'
import Mascot from '../components/Mascot'
import { DIMENSIONS } from '../types'

export default function Home() {
  const [info, setInfo] = useState<any>(null)
  const [features, setFeatures] = useState<any[]>([])

  useEffect(() => {
    getHomeInfo().then(r => setInfo(r.data))
    getFeatures().then(r => setFeatures(r.data))
  }, [])

  if (!info) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-primary-600">加载中...</div>
      </div>
    )
  }

  return (
    <div className="fade-in">
      {/* 顶部Hero区域 - 浅米色背景，吉祥物+标题 */}
      <section className="relative py-16 bg-gradient-to-b from-cream-50 to-cream-100">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <div className="flex justify-center mb-6">
            <Mascot size={120} />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold text-primary-600 mb-3" style={{ fontFamily: '"Songti SC", SimSun, serif' }}>
            五音疗愈
          </h1>
          <p className="text-lg text-primary-700 mb-2">基于同异反SPA模型 · 中医情志疗愈系统</p>
          <p className="text-sm text-gray-500 mt-2">从情志测评到疗效追踪，SPA数学模型驱动个性化五音干预闭环</p>
        </div>
      </section>

      {/* 数据统计 - 四卡片 */}
      <section className="max-w-6xl mx-auto px-4 -mt-6 relative z-10">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard icon="👥" label="用户数量" value={info.stats.total_assessments} />
          <StatCard icon="📋" label="测评次数" value={info.stats.total_assessments} />
          <StatCard icon="🎵" label="五音曲目" value={info.stats.total_tracks} />
          <StatCard icon="📝" label="疗愈方案" value={6} />
        </div>
      </section>

      {/* 五志测评介绍 */}
      <section className="max-w-6xl mx-auto px-4 py-16">
        <h2 className="page-title page-title-decoration">五志情志测评</h2>
        <p className="page-subtitle">基于同异反SPA模型，请根据真实感受作答</p>
        <div className="card-flat mt-8 max-w-3xl mx-auto">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-primary-500 text-xl">🌿</span>
            <h3 className="text-lg font-bold text-primary-700">喜志·徵音（心）</h3>
          </div>
          <p className="text-sm text-gray-500 mb-4">请根据最近两周的感受，为以下描述打分（1=完全不符合，5=完全符合）</p>
          <div className="space-y-3 text-sm text-gray-700">
            <div className="flex items-center justify-between py-2 border-b border-gray-100">
              <span>· 1. 我经常感到内心充满喜悦</span>
              <div className="flex gap-1">
                {[1,2,3,4,5].map(n => <span key={n} className="choice-btn">{n}</span>)}
              </div>
            </div>
            <div className="flex items-center justify-between py-2 border-b border-gray-100">
              <span>· 2. 我对生活感到满足和幸福</span>
              <div className="flex gap-1">
                {[1,2,3,4,5].map(n => <span key={n} className="choice-btn">{n}</span>)}
              </div>
            </div>
            <div className="flex items-center justify-between py-2 border-b border-gray-100">
              <span>· 3. 我容易因为小事而开心</span>
              <div className="flex gap-1">
                {[1,2,3,4,5].map(n => <span key={n} className="choice-btn">{n}</span>)}
              </div>
            </div>
            <div className="flex items-center justify-between py-2">
              <span>· 4. 我总能在生活中找到美好</span>
              <div className="flex gap-1">
                {[1,2,3,4,5].map(n => <span key={n} className="choice-btn">{n}</span>)}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SPA核心原理 */}
      <section className="bg-primary-50/40 py-16">
        <div className="max-w-6xl mx-auto px-4">
          <h2 className="page-title page-title-decoration">SPA 同异反 · 三大优势</h2>
          <p className="page-subtitle">
            赵克勤集对分析理论，将模糊情志数据 <span className="text-primary-600 font-medium">精准量化</span>
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-10">
            <FeatureCard
              icon="📈"
              title="情绪量化"
              desc={<>五级Likert量表同异反赋值，<br/>生成三元联系数 U = a + bi + cj，<br/>将主观情绪转化为客观数据。</>}
            />
            <FeatureCard
              icon="🎯"
              title="精准辨证"
              desc={<>计算情志态势度 S 值，<br/>自动划分 稳态·轻度·中度·重度<br/>四级失衡等级。</>}
            />
            <FeatureCard
              icon="💊"
              title="个性化干预"
              desc={<>基于 S 值排序，自动识别<br/>主次失调情志，结合五行生克<br/>生成"一人一方"音疗处方。</>}
            />
          </div>
        </div>
      </section>

      {/* 核心功能入口 - 4大功能图标 */}
      <section className="max-w-6xl mx-auto px-4 py-16">
        <h2 className="page-title page-title-decoration">核心功能 入口</h2>
        <p className="page-subtitle">从测评到干预，全链路数字化闭环</p>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-8">
          {[
            { icon: '📋', title: '用户情志测评', desc: '采集五志原始数据', path: '/assessment' },
            { icon: '📊', title: 'SPA同异反数学建模', desc: '三元联系数量化分析', path: '/analysis' },
            { icon: '🔍', title: '五志辨证分析', desc: '识别主次失衡情志', path: '/analysis' },
            { icon: '🧠', title: '五音智能匹配', desc: '自动匹配对应五音', path: '/intervention' },
            { icon: '📝', title: '个性化音疗处方', desc: '一人一方精准干预', path: '/intervention' },
            { icon: '🔄', title: '疗效追踪反馈', desc: '动态监测情志变化', path: '/archive' },
            { icon: '🗄️', title: '个人情志档案', desc: '历史测评记录管理', path: '/archive' },
            { icon: '🔬', title: '科研数据导出', desc: '标准化数据集下载', path: '/research' },
          ].map((item, i) => (
            <Link
              key={i}
              to={item.path}
              className="card-flat text-center hover:shadow-md hover:-translate-y-1 transition-all"
            >
              <div className="text-4xl mb-3">{item.icon}</div>
              <div className="font-bold text-primary-700 mb-1 text-sm">{item.title}</div>
              <div className="text-xs text-gray-500">{item.desc}</div>
            </Link>
          ))}
        </div>
      </section>

      {/* 适合人群 */}
      <section className="bg-primary-50/40 py-16">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <h2 className="page-title page-title-decoration">适合 <span className="text-primary-600">这样的你</span></h2>
          <p className="page-subtitle">
            无论你是情绪亚健康、焦虑内耗，还是敏感胆怯，<br/>
            五志五音疗愈系统都能为你提供 <span className="text-primary-600">精准</span> 的身心调护
          </p>
          <div className="flex flex-wrap gap-3 justify-center mt-8">
            {[
              { icon: '💢', label: '焦虑内耗' },
              { icon: '☔️', label: '低落压抑' },
              { icon: '💧', label: '敏感胆怯' },
              { icon: '🔥', label: '易怒烦躁' },
              { icon: '🌊', label: '身心失衡' },
              { icon: '🌙', label: '失眠多梦' },
            ].map((item, i) => (
              <div key={i} className="px-5 py-2.5 bg-white border border-primary-200 rounded-full text-sm font-medium text-primary-700 shadow-sm">
                <span className="mr-1">{item.icon}</span>
                {item.label}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 学术背书 */}
      <section className="max-w-6xl mx-auto px-4 py-16">
        <h2 className="page-title page-title-decoration">学术 <span className="text-primary-600">背书</span></h2>
        <p className="page-subtitle">所有算法与干预方案均有权威文献与专著支撑</p>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-8">
          {[
            { icon: '📖', title: '黄帝内经', desc: '五志·五脏·五音理论源头', tag: '核心经典' },
            { icon: '🧠', title: '五志理论', desc: '心·喜 肝·怒 脾·思\n肺·悲 肾·恐', tag: '中医基础' },
            { icon: '🧮', title: '赵克勤 SPA 模型', desc: '同异反集对分析\n不确定性数学', tag: '核心算法' },
            { icon: '🧪', title: '中医药学研究', desc: '五音疗愈现代机制\n神经内分泌调节', tag: '科研支撑' },
          ].map((item, i) => (
            <div key={i} className="card-flat text-center">
              <div className="text-4xl mb-3">{item.icon}</div>
              <h3 className="font-bold text-base mb-2 text-gray-800">{item.title}</h3>
              <p className="text-xs text-gray-500 whitespace-pre-line mb-3 leading-relaxed">{item.desc}</p>
              <span className="inline-block px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-xs font-medium">
                {item.tag}
              </span>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="py-16 text-center bg-gradient-to-b from-cream-50 to-cream-100">
        <h2 className="text-2xl font-bold text-primary-700 mb-4">开始你的情志疗愈之旅</h2>
        <p className="text-gray-500 mb-6">8分钟测评，生成专属五音疗愈方案</p>
        <div className="flex justify-center gap-3">
          <Link to="/assessment" className="btn-green-pill text-base px-8 py-3">
            立即开始测评 →
          </Link>
          <Link to="/knowledge" className="btn-secondary text-base px-8 py-3">
            了解SPA原理
          </Link>
        </div>
      </section>
    </div>
  )
}

function StatCard({ icon, label, value }: { icon: string; label: string; value: number }) {
  return (
    <div className="card-flat text-center">
      <div className="text-3xl mb-2">{icon}</div>
      <div className="text-2xl font-bold text-gray-800">{value}</div>
      <div className="text-xs text-gray-500 mt-1">{label}</div>
    </div>
  )
}

function FeatureCard({ icon, title, desc }: { icon: string; title: string; desc: React.ReactNode }) {
  return (
    <div className="card-flat text-center hover:shadow-md transition-shadow">
      <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-primary-50 flex items-center justify-center text-3xl">
        {icon}
      </div>
      <h3 className="font-bold text-lg text-primary-700 mb-3">{title}</h3>
      <p className="text-sm text-gray-600 leading-relaxed">{desc}</p>
    </div>
  )
}
