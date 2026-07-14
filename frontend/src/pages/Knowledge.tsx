import { useEffect, useState } from 'react'
import { getTheories, getReferences, getInnovations } from '../api'

export default function Knowledge() {
  const [theories, setTheories] = useState<any[]>([])
  const [refs, setRefs] = useState<string[]>([])
  const [innovations, setInnovations] = useState<any[]>([])
  const [tab, setTab] = useState<'theory' | 'innovation' | 'references'>('theory')

  useEffect(() => {
    getTheories().then(r => setTheories(r.data))
    getReferences().then(r => setRefs(r.data))
    getInnovations().then(r => setInnovations(r.data))
  }, [])

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 fade-in">
      {/* 标题 */}
      <div className="text-center mb-8">
        <h1 className="page-title page-title-decoration">学术智库</h1>
        <p className="page-subtitle">中医五志理论溯源 · SPA模型原理 · GB/T 7714 参考文献</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-6 justify-center">
        <TabButton active={tab === 'theory'} onClick={() => setTab('theory')}>📖 理论科普</TabButton>
        <TabButton active={tab === 'innovation'} onClick={() => setTab('innovation')}>💡 创新亮点</TabButton>
        <TabButton active={tab === 'references'} onClick={() => setTab('references')}>📚 参考文献</TabButton>
      </div>

      {tab === 'theory' && (
        <div className="space-y-4">
          {/* SPA模型三大优势 - 同首页 */}
          <div className="card-flat">
            <div className="text-center mb-6">
              <h2 className="text-2xl font-bold text-primary-700">SPA 同异反 · 三大优势</h2>
              <p className="text-sm text-gray-500 mt-2">
                赵克勤集对分析理论，将模糊情志数据 <span className="text-primary-600 font-medium">精准量化</span>
              </p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {[
                { icon: '📈', title: '情绪量化', desc: '五级Likert量表同异反赋值，生成三元联系数 U = a + bi + cj，将主观情绪转化为客观数据。' },
                { icon: '🎯', title: '精准辨证', desc: '计算情志态势度 S 值，自动划分 稳态·轻度·中度·重度 四级失衡等级。' },
                { icon: '💊', title: '个性化干预', desc: '基于 S 值排序，自动识别主次失调情志，结合五行生克生成"一人一方"音疗处方。' },
              ].map((f, i) => (
                <div key={i} className="text-center p-4">
                  <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-primary-50 flex items-center justify-center text-3xl">
                    {f.icon}
                  </div>
                  <h3 className="font-bold text-primary-700 mb-2">{f.title}</h3>
                  <p className="text-sm text-gray-600 leading-relaxed">{f.desc}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 同异反含义解释 */}
          <div className="card-flat">
            <h3 className="text-xl font-bold text-primary-700 mb-4 text-center">三元联系数 U = a + bi + cj</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center p-4">
                <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-green-100 text-green-600 flex items-center justify-center text-3xl font-serif font-bold">
                  a
                </div>
                <h4 className="font-bold text-green-700 mb-2">同一度</h4>
                <p className="text-xs text-gray-500">同一性：表示情志与健康标准的接近程度</p>
              </div>
              <div className="text-center p-4">
                <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-yellow-100 text-yellow-600 flex items-center justify-center text-3xl font-serif font-bold">
                  b
                </div>
                <h4 className="font-bold text-yellow-700 mb-2">差异度</h4>
                <p className="text-xs text-gray-500">差异性：反映情志波动的不确定性区间</p>
              </div>
              <div className="text-center p-4">
                <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-red-100 text-red-600 flex items-center justify-center text-3xl font-serif font-bold">
                  c
                </div>
                <h4 className="font-bold text-red-700 mb-2">对立度</h4>
                <p className="text-xs text-gray-500">对立性：指示情志偏离健康的严重程度</p>
              </div>
            </div>
            <div className="mt-4 p-3 bg-primary-50/50 rounded-lg text-center">
              <code className="text-primary-800 font-mono text-base">a + b + c = 1</code>
              <span className="text-xs text-gray-500 ml-3">a 为差异标记，j 为对立标记</span>
            </div>
          </div>

          {/* 数字化疗愈全流程 */}
          <div className="card-flat">
            <div className="flex items-center gap-2 mb-4">
              <span className="text-primary-500">🌱</span>
              <h2 className="text-xl font-bold text-primary-700">数字化疗愈全流程</h2>
            </div>
            <p className="text-sm text-gray-500 mb-6">从情志测评到疗效追踪，SPA 数学模型驱动个性化五音干预闭环。</p>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {[
                { icon: '📋', title: '用户情志测评', desc: '采集五志原始数据' },
                { icon: '📊', title: 'SPA同异反数学建模', desc: '三元联系数量化分析' },
                { icon: '🔍', title: '五志辨证分析', desc: '识别主次失衡情志' },
                { icon: '🧠', title: '五音智能匹配', desc: '自动匹配对应五音' },
                { icon: '📝', title: '个性化音疗处方', desc: '一人一方精准干预' },
                { icon: '🔄', title: '疗效追踪反馈', desc: '动态监测情志变化' },
              ].map((step, i) => (
                <div key={i} className="text-center p-4 bg-cream-50 rounded-lg">
                  <div className="text-2xl mb-2">{step.icon}</div>
                  <div className="font-bold text-sm text-primary-700 mb-1">{step.title}</div>
                  <div className="text-xs text-gray-500">{step.desc}</div>
                </div>
              ))}
            </div>
          </div>

          {/* 理论详情 */}
          {theories.map(t => (
            <div key={t.id} className="card-flat">
              <div className="flex items-center gap-2 mb-2">
                <span className="px-2 py-1 bg-primary-50 text-primary-700 text-xs rounded">{t.category}</span>
              </div>
              <h3 className="text-lg font-bold text-primary-700 mb-2">{t.title}</h3>
              <p className="text-sm text-gray-500 mb-3 italic">{t.summary}</p>
              <p className="text-gray-700 leading-relaxed text-sm">{t.content}</p>
            </div>
          ))}
        </div>
      )}

      {tab === 'innovation' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {innovations.map(i => (
            <div key={i.id} className="card-flat">
              <div className="text-5xl mb-3">{i.icon}</div>
              <h3 className="text-xl font-bold text-primary-700 mb-2">{i.title}</h3>
              <p className="text-gray-700 leading-relaxed text-sm">{i.content}</p>
            </div>
          ))}
        </div>
      )}

      {tab === 'references' && (
        <div className="card-flat">
          <h3 className="text-lg font-bold mb-4 text-primary-700">📚 权威参考文献（GB/T 7714 国标格式）</h3>
          <ol className="space-y-2 list-decimal list-inside text-sm">
            {refs.map((r, i) => (
              <li key={i} className="text-gray-700 leading-relaxed">{r}</li>
            ))}
          </ol>
        </div>
      )}
    </div>
  )
}

function TabButton({ active, onClick, children }: { active: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      className={`px-5 py-2 rounded-full text-sm font-medium transition-colors ${
        active ? 'bg-primary-500 text-white shadow-sm' : 'bg-white text-primary-600 border border-primary-200 hover:bg-primary-50'
      }`}
    >
      {children}
    </button>
  )
}
