import { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { getResearchOverview, getDimensionStats } from '../api'
import { DIMENSIONS, LEVEL_COLORS } from '../types'

export default function Research() {
  const [overview, setOverview] = useState<any>(null)
  const [dimStats, setDimStats] = useState<Record<string, any>>({})

  useEffect(() => {
    getResearchOverview().then(r => setOverview(r.data))
    Object.keys(DIMENSIONS).forEach(d => {
      getDimensionStats(d).then(r => setDimStats(prev => ({ ...prev, [d]: r.data })))
    })
  }, [])

  if (!overview) return <div className="text-center py-12 text-primary-600">加载中...</div>

  const overviewOption = {
    title: { text: '各情志失衡等级分布', left: 'center', textStyle: { color: '#2d5a26', fontSize: 14 } },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { top: 30 },
    grid: { top: 70, left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: Object.values(DIMENSIONS).map(d => d.emotion + '志') },
    yAxis: { type: 'value' },
    series: ['稳态平和', '轻度失衡', '中度失调', '重度偏颇'].map(lv => ({
      name: lv,
      type: 'bar',
      stack: 'total',
      itemStyle: { color: LEVEL_COLORS[lv] },
      data: Object.keys(DIMENSIONS).map(d => overview.level_distribution[d][lv] || 0)
    }))
  }

  const primaryOption = {
    title: { text: '核心失调情志分布', left: 'center', textStyle: { color: '#2d5a26', fontSize: 14 } },
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: Object.entries(overview.primary_distribution).map(([k, v]: any) => ({
        name: k,
        value: v
      })).filter((d: any) => d.value > 0),
      label: { formatter: '{b}\n{c} ({d}%)' }
    }]
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 fade-in">
      <div className="text-center mb-8">
        <h1 className="page-title page-title-decoration">科研数据管理中心</h1>
        <p className="page-subtitle">脱敏存储 · 批量导出 · 统计报表 · 模型溯源</p>
      </div>

      {/* 关键数据 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <StatCard icon="📊" label="有效测评数" value={overview.total_assessments} color="#4a8c3f" />
        <StatCard icon="⚠️" label="无效问卷" value={overview.invalid_assessments} color="#C0392B" />
        <StatCard icon="✓" label="数据有效率" value={`${overview.valid_rate}%`} color="#7FB069" />
        <StatCard icon="🧬" label="复合证型" value={Object.keys(overview.composite_distribution).length} color="#E07A5F" />
      </div>

      {/* 图表 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="card-flat">
          <ReactECharts option={overviewOption} style={{ height: '380px' }} />
        </div>
        <div className="card-flat">
          <ReactECharts option={primaryOption} style={{ height: '380px' }} />
        </div>
      </div>

      {/* 单维度详细统计 */}
      <div className="card-flat mb-6">
        <h2 className="text-lg font-bold mb-4 text-primary-700">📊 单维度深度分析</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.entries(DIMENSIONS).map(([key, d]) => {
            const stat = dimStats[key]
            if (!stat) return null
            return (
              <div key={key} className="p-4 border-2 rounded-xl" style={{ borderColor: d.color + '40' }}>
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-bold" style={{ color: d.color }}>{d.emotion}志</h3>
                  <span className="text-xs text-gray-500">样本 {stat.sample_size}</span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-xs">
                  <div>均值: <span className="font-bold">{stat.S_stats.mean}</span></div>
                  <div>最大: <span className="font-bold">{stat.S_stats.max}</span></div>
                  <div>最小: <span className="font-bold">{stat.S_stats.min}</span></div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* 复合证型分布 */}
      {Object.keys(overview.composite_distribution).length > 0 && (
        <div className="card-flat mb-6">
          <h2 className="text-lg font-bold mb-4 text-primary-700">🧬 复合证型分布</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {Object.entries(overview.composite_distribution).map(([k, v]: any) => (
              <div key={k} className="p-4 border border-gray-100 rounded-lg bg-cream-50">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-primary-700">{k}</span>
                  <span className="text-2xl font-bold text-primary-600">{v}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 导出按钮 */}
      <div className="text-center">
        <a href="/api/research/export/all" className="btn-green-pill inline-block">
          📥 导出全部科研数据(Excel)
        </a>
      </div>
    </div>
  )
}

function StatCard({ icon, label, value, color }: { icon: string; label: string; value: any; color: string }) {
  return (
    <div className="card-flat text-center">
      <div className="text-3xl mb-2">{icon}</div>
      <div className="text-3xl font-bold" style={{ color }}>{value}</div>
      <div className="text-xs text-gray-500 mt-1">{label}</div>
    </div>
  )
}
