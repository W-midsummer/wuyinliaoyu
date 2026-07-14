import { useEffect, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import ReactECharts from 'echarts-for-react'
import { getSpaReport, getAssessment, getFormula } from '../api'
import { DIMENSIONS, LEVEL_COLORS } from '../types'

export default function Analysis() {
  const [params] = useSearchParams()
  const assessmentId = params.get('assessment_id')
  const [report, setReport] = useState<any>(null)
  const [detail, setDetail] = useState<any>(null)
  const [formula, setFormula] = useState<any>(null)

  useEffect(() => {
    if (assessmentId) {
      getSpaReport(Number(assessmentId)).then(r => setReport(r.data))
      getAssessment(Number(assessmentId)).then(r => setDetail(r.data))
    }
    getFormula().then(r => setFormula(r.data))
  }, [assessmentId])

  if (!assessmentId) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12 text-center">
        <h2 className="text-xl font-bold text-primary-700 mb-4">请先完成测评</h2>
        <Link to="/assessment" className="btn-green-pill">前往测评 →</Link>
      </div>
    )
  }

  if (!report || !detail) {
    return <div className="text-center py-12 text-primary-600">加载中...</div>
  }

  // 无效问卷的SPA数据可能为null
  if (!detail.is_valid || !detail.spa_result) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12 text-center">
        <div className="card-flat">
          <div className="text-5xl mb-4">⚠️</div>
          <h2 className="text-xl font-bold text-red-700 mb-2">问卷无效</h2>
          <p className="text-gray-600 mb-2">{detail.invalid_reason || '本份测评数据无效'}</p>
          <p className="text-sm text-gray-400 mb-4">测评ID: {assessmentId}</p>
          <Link to="/assessment" className="btn-green-pill">重新测评</Link>
        </div>
      </div>
    )
  }

  const radarOption = {
    tooltip: {},
    radar: {
      indicator: report.radar_chart.indicator,
      shape: 'polygon',
      splitNumber: 4,
      axisName: { color: '#2d5a26', fontSize: 12 },
      splitLine: { lineStyle: { color: '#bbd9a0' } },
      splitArea: { areaStyle: { color: ['rgba(106,168,70,0.05)', 'rgba(106,168,70,0.02)'] } }
    },
    series: [{
      type: 'radar',
      data: report.radar_chart.data.map((d: any) => ({
        value: d.value.map((v: number) => Math.min(v, 10)),
        name: d.name,
        areaStyle: { color: 'rgba(106,168,70,0.3)' },
        lineStyle: { color: '#4a8c3f', width: 2 }
      }))
    }]
  }

  const barOption = {
    tooltip: { trigger: 'axis' },
    legend: { data: report.bar_chart.series.map((s: any) => s.name) },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: report.bar_chart.categories },
    yAxis: { type: 'value' },
    series: report.bar_chart.series.map((s: any) => ({
      name: s.name,
      type: 'bar',
      data: s.data,
      itemStyle: {
        color: s.name === '同值ā' ? '#7FB069' : s.name === '异值b̄' ? '#E6B85C' : '#E07A5F'
      }
    }))
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 fade-in">
      {/* 标题 */}
      <div className="text-center mb-8">
        <h1 className="page-title page-title-decoration">SPA 五志分析报告</h1>
        <p className="page-subtitle">基于同异反集对分析模型的精准情志量化评估</p>
      </div>

      {/* 报告头 */}
      <div className="card-flat mb-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-xs text-gray-400">测评编号</div>
            <div className="font-mono text-lg">#{assessmentId}</div>
            <div className="text-xs text-gray-400 mt-2">测评时间</div>
            <div className="text-sm">{new Date(detail.created_at).toLocaleString('zh-CN')}</div>
          </div>
          {report.composite_pattern && (
            <span className="px-4 py-2 rounded-full text-white text-sm" style={{ backgroundColor: LEVEL_COLORS['重度偏颇'] }}>
              ⚠️ {report.composite_pattern}
            </span>
          )}
        </div>
      </div>

      {/* 主次情志 */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div className="card-flat">
          <div className="text-xs text-gray-400 mb-1">核心失调情志</div>
          <div className="text-2xl font-bold text-primary-700">
            {DIMENSIONS[report.primary_emotion as keyof typeof DIMENSIONS]?.emotion}志
            <span className="text-sm text-gray-500 ml-2 font-normal">
              ({DIMENSIONS[report.primary_emotion as keyof typeof DIMENSIONS]?.organ}·{DIMENSIONS[report.primary_emotion as keyof typeof DIMENSIONS]?.tune}音)
            </span>
          </div>
        </div>
        <div className="card-flat">
          <div className="text-xs text-gray-400 mb-1">兼夹情志</div>
          <div className="text-2xl font-bold text-primary-600">
            {DIMENSIONS[report.secondary_emotion as keyof typeof DIMENSIONS]?.emotion}志
            <span className="text-sm text-gray-500 ml-2 font-normal">
              ({DIMENSIONS[report.secondary_emotion as keyof typeof DIMENSIONS]?.organ})
            </span>
          </div>
        </div>
      </div>

      {/* 雷达图 + 柱状图 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="card-flat">
          <h3 className="font-bold text-base mb-3 text-primary-700">五志态势度S值对比</h3>
          <ReactECharts option={radarOption} style={{ height: '320px' }} />
          <p className="text-xs text-gray-500 mt-2">S值越大情志越稳态，S值越小情志越偏颇</p>
        </div>
        <div className="card-flat">
          <h3 className="font-bold text-base mb-3 text-primary-700">同异反三参数柱状图</h3>
          <ReactECharts option={barOption} style={{ height: '320px' }} />
          <p className="text-xs text-gray-500 mt-2">ā+b̄+c̄=1，a为平和态、b为差异态、c为对立态</p>
        </div>
      </div>

      {/* 五志详细结果 */}
      <div className="card-flat mb-6">
        <h3 className="font-bold text-base mb-3 text-primary-700">五志详细结果</h3>
        <div className="space-y-3">
          {Object.entries(detail.spa_result.dimensions).map(([key, d]: any) => {
            const info = DIMENSIONS[key as keyof typeof DIMENSIONS]
            const levelColor = LEVEL_COLORS[d.level] || '#7FB069'
            return (
              <div key={key} className="p-3 border border-gray-100 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: info.color }}></div>
                    <span className="font-bold">{d.name}</span>
                    <span className="text-xs text-gray-500">({info.organ}·{info.tune})</span>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs text-white" style={{ backgroundColor: levelColor }}>
                    {d.level}
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-sm">
                  <div>同值ā: <span className="font-mono font-bold" style={{ color: '#7FB069' }}>{d.a}</span></div>
                  <div>异值b̄: <span className="font-mono font-bold" style={{ color: '#E6B85C' }}>{d.b}</span></div>
                  <div>反值c̄: <span className="font-mono font-bold" style={{ color: '#E07A5F' }}>{d.c}</span></div>
                </div>
                <div className="mt-2 text-sm">
                  态势度 S = <span className="font-mono font-bold text-primary-700">{d.S}</span>
                  <span className="text-gray-500 ml-2">策略: {d.strategy}</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* SPA核心公式 */}
      {formula && (
        <div className="card-flat mb-6">
          <h3 className="font-bold text-base mb-3 text-primary-700">🧮 SPA 核心公式</h3>
          <div className="space-y-3">
            {formula.formulas.map((f: any, i: number) => (
              <div key={i} className="p-3 bg-primary-50/50 rounded-lg">
                <div className="font-bold text-primary-700 mb-1 text-sm">{f.name}</div>
                <code className="block bg-white px-3 py-2 rounded text-sm font-mono text-primary-800 my-2">
                  {f.expression}
                </code>
                <div className="text-sm text-gray-600">{f.description}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 操作按钮 */}
      <div className="flex flex-wrap gap-3">
        <Link to={`/intervention?assessment_id=${assessmentId}`} className="btn-green-pill">
          查看个性化五音处方 →
        </Link>
        <Link to="/archive" className="btn-secondary">📁 我的档案</Link>
        <a href={`/api/archive/export/pdf/${assessmentId}`} target="_blank" className="btn-secondary">📄 学术版PDF</a>
        <a href={`/api/archive/export/pdf-popular/${assessmentId}`} target="_blank" className="btn-secondary">🌿 通俗版PDF</a>
        <a href={`/api/archive/export/prescription-pdf/${assessmentId}`} target="_blank" className="btn-secondary">🎵 处方报告</a>
        <a href={`/api/archive/export/excel/${assessmentId}`} className="btn-secondary">📊 Excel数据</a>
      </div>
    </div>
  )
}
