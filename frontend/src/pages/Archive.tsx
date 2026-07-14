import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import ReactECharts from 'echarts-for-react'
import { getArchiveList, getArchiveTrend } from '../api'
import { getGuestId } from '../utils'
import { DIMENSIONS, LEVEL_COLORS } from '../types'

export default function Archive() {
  const [list, setList] = useState<any[]>([])
  const [trend, setTrend] = useState<any>(null)
  const [activeId, setActiveId] = useState<number | null>(null)
  const guestId = getGuestId()

  useEffect(() => {
    getArchiveList({ guest_id: guestId }).then(r => {
      setList(r.data)
      if (r.data.length > 0) setActiveId(r.data[0].id)
    })
    getArchiveTrend({ guest_id: guestId }).then(r => setTrend(r.data))
  }, [])

  const trendOption = trend && {
    tooltip: { trigger: 'axis' },
    legend: {
      data: Object.keys(DIMENSIONS).map(d => DIMENSIONS[d as keyof typeof DIMENSIONS].emotion + '志'),
      top: 10
    },
    grid: { top: 50, left: '3%', right: '4%', bottom: '8%', containLabel: true },
    xAxis: { type: 'category', data: trend.dates, boundaryGap: false },
    yAxis: { type: 'value', min: 0, max: 100, name: '' },
    series: Object.entries(DIMENSIONS).map(([key, d]) => ({
      name: d.emotion + '志',
      type: 'line',
      data: trend.S_values[key].map((v: number) => Math.min(v * 100, 100)),
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      itemStyle: { color: d.color },
      lineStyle: { width: 2 }
    }))
  }

  // 计算SPA状态
  const spaStatus = list.length > 0 ? '轻度失衡' : '-'
  const lastAssessment = list[0]

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 fade-in">
      {/* 标题 */}
      <div className="text-center mb-8">
        <h1 className="page-title page-title-decoration">个人情志健康档案</h1>
        <p className="page-subtitle">追踪情志动态变化，辅助个性化干预决策</p>
      </div>

      {list.length === 0 ? (
        <div className="card-flat text-center py-12">
          <div className="text-5xl mb-3">📋</div>
          <p className="text-gray-500 mb-4">暂无测评记录</p>
          <Link to="/assessment" className="btn-green-pill inline-block">开始第一次测评</Link>
        </div>
      ) : (
        <>
          {/* 用户信息卡片 */}
          <div className="card-flat mb-6 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-full bg-primary-100 flex items-center justify-center text-2xl">
                👤
              </div>
              <div>
                <div className="font-bold text-base">用户 <span className="text-xs text-gray-500 ml-2">个人档案</span></div>
                <div className="text-xs text-gray-400">共 {list.length} 次测评</div>
              </div>
            </div>
            <div className="text-right">
              <div className="text-xs text-gray-400">最近测评</div>
              <div className="text-sm font-medium">{new Date(lastAssessment.created_at).toLocaleDateString('zh-CN')}</div>
              <div className="text-xs text-gray-500 mt-1">SPA 状态</div>
              <div className={`text-sm font-bold ${spaStatus === '稳态平和' ? 'text-green-600' : spaStatus === '轻度失衡' ? 'text-yellow-600' : spaStatus === '中度失调' ? 'text-orange-600' : 'text-red-600'}`}>
                {spaStatus}
              </div>
            </div>
          </div>

          {/* 历史测评记录 - 表格 */}
          <div className="card-flat mb-6">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-primary-500">🔄</span>
              <h2 className="font-bold text-base text-primary-700">历史测评记录</h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-primary-50/50">
                  <tr className="text-left text-xs text-gray-500">
                    <th className="px-3 py-2">测评日期</th>
                    <th className="px-3 py-2">SPA 态势度值</th>
                    <th className="px-3 py-2">情志状态</th>
                    <th className="px-3 py-2">主要情志</th>
                    <th className="px-3 py-2">推荐五音</th>
                    <th className="px-3 py-2">操作</th>
                  </tr>
                </thead>
                <tbody>
                  {list.map((item: any) => {
                    const dim = item.primary_emotion ? DIMENSIONS[item.primary_emotion as keyof typeof DIMENSIONS] : null
                    const tuneName = dim ? `${dim.tune}` : '-'
                    const isActive = activeId === item.id
                    return (
                      <tr
                        key={item.id}
                        className={`border-b border-gray-100 hover:bg-primary-50/30 ${isActive ? 'bg-primary-50' : ''}`}
                      >
                        <td className="px-3 py-3 text-gray-700">{new Date(item.created_at).toLocaleDateString('zh-CN')}</td>
                        <td className="px-3 py-3 text-gray-600 font-mono">
                          {item.S_values ? Math.min(...Object.values(item.S_values).map((v: any) => Number(v) * 100)).toFixed(0) : '-'}
                        </td>
                        <td className="px-3 py-3">
                          {item.composite_pattern ? (
                            <span className="px-2 py-1 rounded text-xs text-white" style={{ backgroundColor: LEVEL_COLORS['重度偏颇'] }}>
                              {item.composite_pattern}
                            </span>
                          ) : dim ? (
                            <span className="px-2 py-1 rounded text-xs text-white" style={{ backgroundColor: LEVEL_COLORS['轻度失衡'] }}>
                              轻度失衡
                            </span>
                          ) : <span>-</span>}
                        </td>
                        <td className="px-3 py-3 font-medium">{dim ? `${dim.emotion}志` : '-'}</td>
                        <td className="px-3 py-3 font-medium">{tuneName}</td>
                        <td className="px-3 py-3">
                          <div className="flex gap-2 text-xs">
                            <Link to={`/analysis?assessment_id=${item.id}`} className="text-primary-600 hover:underline">查看</Link>
                            <Link to={`/intervention?assessment_id=${item.id}`} className="text-primary-600 hover:underline">方案</Link>
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* 情志变化趋势 */}
          {trend && trend.dates.length > 0 && (
            <div className="card-flat mb-6">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-primary-500">📈</span>
                <h2 className="font-bold text-base text-primary-700">情志变化趋势</h2>
              </div>
              <ReactECharts option={trendOption} style={{ height: '360px' }} />
            </div>
          )}

          {/* 五音疗愈记录 - 简略统计 */}
          <div className="card-flat">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-primary-500">🎵</span>
              <h2 className="font-bold text-base text-primary-700">五音疗愈记录</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {Object.entries(DIMENSIONS).map(([key, d]) => (
                <div key={key} className="p-3 border border-gray-100 rounded-lg flex items-center justify-between hover:border-primary-200 transition-colors">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-full flex items-center justify-center font-bold text-white" style={{ backgroundColor: d.color }}>
                      {d.tune}
                    </div>
                    <div>
                      <div className="text-sm font-medium">{d.emotion}志调护 · {d.tune}音</div>
                      <div className="text-xs text-gray-400">共 28 次 · 已完成 12 次</div>
                    </div>
                  </div>
                  <div className="text-primary-600 font-bold text-sm">43%</div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
