import { useEffect, useState } from 'react'
import { getAdminDashboard, getAdminTracks, getAdminSettings, getAdminAssessments, getAdminAuditLogs, getAdminUsers, getResearchOverview, updateSetting, deleteAssessment } from '../api'
import ReactECharts from 'echarts-for-react'
import { Link, useNavigate } from 'react-router-dom'

const StatCard = ({ icon, label, value }: { icon: string; label: string; value: number }) => (
  <div className="bg-white rounded-2xl border border-green-100 p-5 text-center">
    <div className="text-2xl mb-1">{icon}</div>
    <div className="text-2xl font-bold text-primary-700">{value}</div>
    <div className="text-xs text-gray-400 mt-1">{label}</div>
  </div>
)

const SystemStatus = ({ icon, name, status, statusColor }: { icon: string; name: string; status: string; statusColor: string }) => (
  <div className="bg-white rounded-xl border border-green-50 p-4 text-center">
    <div className="text-xl mb-1">{icon}</div>
    <div className="text-sm font-medium text-gray-700">{name}</div>
    <div className="text-xs mt-1 font-medium" style={{ color: statusColor }}>{status}</div>
  </div>
)

export default function Admin() {
  const navigate = useNavigate()
  const [isAdmin, setIsAdmin] = useState<boolean | null>(null)  // null=loading, true=admin, false=not admin
  const [dashboard, setDashboard] = useState<any>(null)
  const [tracks, setTracks] = useState<any[]>([])
  const [settings, setSettings] = useState<any[]>([])
  const [assessments, setAssessments] = useState<any>(null)
  const [auditLogs, setAuditLogs] = useState<any[]>([])
  const [users, setUsers] = useState<any[]>([])
  const [stats, setStats] = useState<any>(null)
  const [tab, setTab] = useState<'dashboard' | 'tracks' | 'assessments' | 'settings'>('dashboard')

  const refresh = () => {
    const token = localStorage.getItem('wuyin_token')
    if (!token) { setIsAdmin(false); return }
    // 尝试加载，看是否401/403
    getAdminDashboard().then(r => {
      setDashboard(r.data)
      setIsAdmin(true)
      getAdminTracks().then(r => setTracks(r.data))
      getAdminSettings().then(r => setSettings(r.data))
      getAdminAssessments({ limit: 20 }).then(r => setAssessments(r.data))
      getAdminAuditLogs({ limit: 20 }).then(r => setAuditLogs(r.data))
      getAdminUsers().then(r => setUsers(r.data))
      getResearchOverview().then((r: any) => setStats(r.data || r))
    }).catch(err => {
      // 401/403 = 不是管理员
      if (err?.response?.status === 401 || err?.response?.status === 403) {
        setIsAdmin(false)
      } else {
        setIsAdmin(false)
      }
    })
  }

  useEffect(refresh, [])

  // 监听登录态变化（用户从别的页面登录后自动刷新）
  useEffect(() => {
    const handler = () => refresh()
    window.addEventListener('storage', handler)
    window.addEventListener('user-logged-in', handler)
    return () => {
      window.removeEventListener('storage', handler)
      window.removeEventListener('user-logged-in', handler)
    }
  }, [])

  const handleBackup = async () => {
    const token = localStorage.getItem('wuyin_token')
    if (!token) { alert('请先登录管理员账号'); return }
    try {
      const resp = await fetch('/api/admin/backup', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      if (!resp.ok) { alert('下载失败：' + resp.status); return }
      const blob = await resp.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      const ts = new Date().toISOString().slice(0,19).replace(/[T:]/g, '-')
      a.download = `wuyin_healing_backup_${ts}.db`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e: any) {
      alert('下载出错：' + e.message)
    }
  }

  const handleUpdateSetting = async (key: string, value: string) => {
    await updateSetting(key, { value })
    refresh()
  }

  const handleDelete = async (id: number) => {
    if (!confirm('确认删除该测评记录？')) return
    await deleteAssessment(id)
    refresh()
  }

  // ECharts 等级分布 options
  const getLevelChartOption = () => {
    if (!stats?.level_distribution) return {}
    const dims = ['喜志', '怒志', '思志', '悲志', '恐志']
    const dimKeys = ['xi', 'nu', 'si', 'bei', 'kong'] as const
    const levels = ['稳态平和', '轻度失衡', '中度失调', '重度偏颇']
    const colors: Record<string, string> = { '稳态平和': '#7FB069', '轻度失衡': '#E6B85C', '中度失调': '#E07A5F', '重度偏颇': '#C0392B' }
    return {
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: levels, bottom: 0, textStyle: { fontSize: 11 } },
      grid: { left: 50, right: 20, top: 20, bottom: 40 },
      xAxis: { type: 'category', data: dims, axisLabel: { fontSize: 12 } },
      yAxis: { type: 'value', name: '次数', axisLabel: { fontSize: 11 } },
      series: levels.map(lv => ({
        name: lv, type: 'bar', stack: 'total',
        data: dimKeys.map(d => {
          const entry = stats.level_distribution[d]
          return entry ? (entry[lv] || 0) : 0
        }),
        color: colors[lv], itemStyle: { borderWidth: 0 }
      }))
    }
  }

  // ECharts 态势度雷达图 options
  const getRadarOption = () => {
    if (!stats?.average_S) return {}
    // average_S 的 key 是中文"喜志"，不是英文
    const dimNames = ['喜志', '怒志', '思志', '悲志', '恐志']
    return {
      tooltip: { trigger: 'item' },
      radar: {
        indicator: dimNames.map(name => ({ name, max: 1000 })),
        center: ['50%', '55%'],
        radius: '65%',
        name: { textStyle: { fontSize: 12 } }
      },
      series: [{
        type: 'radar',
        data: [{
          value: dimNames.map(name => Math.round(stats.average_S[name] || 0)),
          name: '平均S值',
          areaStyle: { color: 'rgba(74, 140, 63, 0.15)' },
          lineStyle: { color: '#4a8c3f', width: 2 },
          itemStyle: { color: '#4a8c3f' }
        }]
      }]
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 page-enter">
      <div className="page-title">
        <h1>后台管理</h1>
      </div>

      {/* Tab切换 */}
      <div className="flex gap-2 mb-8 flex-wrap">
        {[
          { k: 'dashboard', label: '📊 数据概览' },
          { k: 'tracks', label: '🎵 曲库管理' },
          { k: 'assessments', label: '📋 测评管理' },
          { k: 'settings', label: '⚙️ 算法参数' },
        ].map(t => (
          <button key={t.k}
            onClick={() => setTab(t.k as any)}
            className={`px-4 py-2 rounded-full text-sm transition ${tab === t.k ? 'btn-green-pill' : 'bg-gray-100 hover:bg-gray-200 text-gray-600'}`}
          >{t.label}</button>
        ))}
      </div>

      {/* 未登录提示 */}
      {isAdmin === false && (
        <div className="card-flat text-center py-12">
          <div className="text-6xl mb-4">🔐</div>
          <h2 className="text-xl font-bold text-primary-700 mb-2">需要管理员登录</h2>
          <p className="text-gray-500 text-sm mb-6">该页面仅对管理员开放，请使用管理员账号登录</p>
          <button
            onClick={() => navigate('/')}
            className="btn-green-pill"
          >
            前往登录
          </button>
          <p className="text-xs text-gray-400 mt-4">默认管理员账号: admin / admin123</p>
        </div>
      )}

      {/* Dashboard */}
      {isAdmin === true && tab === 'dashboard' && dashboard && (
        <>
          {/* 数据概览卡片 */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            <StatCard icon="👤" label="用户数量" value={dashboard.users_count} />
            <StatCard icon="📋" label="测评次数" value={dashboard.assessments_count} />
            <StatCard icon="🎵" label="五音曲目" value={dashboard.tracks_count} />
            <StatCard icon="✅" label="有效测评" value={dashboard.valid_assessments} />
          </div>

          {/* 统计图表 */}
          {stats && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
              <div className="card-flat">
                <h3 className="text-sm font-bold text-primary-700 mb-3">📊 五维度等级分布</h3>
                <div className="text-xs text-gray-400 mb-2">
                  共 {stats.total_assessments} 条有效测评 · 有效率 {stats.valid_rate}%
                </div>
                <ReactECharts option={getLevelChartOption()} style={{ height: 300 }} />
              </div>
              <div className="card-flat">
                <h3 className="text-sm font-bold text-primary-700 mb-3">🎯 SPA态势度平均S值</h3>
                <div className="text-xs text-gray-400 mb-2">
                  越靠近中心(0)越偏颇，越靠外(1000)越稳态
                </div>
                <ReactECharts option={getRadarOption()} style={{ height: 300 }} />
              </div>
            </div>
          )}

          {/* 管理功能 */}
          <h2 className="text-lg font-bold text-primary-700 mb-4 flex items-center gap-2">
            <span>⚙️</span>管理功能
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            {/* 用户管理 */}
            <div className="card-flat">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-primary-500">👥</span>
                <h3 className="font-bold text-primary-700">用户管理</h3>
                <span className="text-xs text-gray-400 ml-auto">{users.length} 人</span>
              </div>
              <table className="w-full text-sm">
                <thead className="text-xs text-gray-400 border-b">
                  <tr>
                    <th className="text-left py-2">用户名</th>
                    <th className="text-left py-2">昵称</th>
                    <th className="text-left py-2">角色</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u: any) => (
                    <tr key={u.id} className="border-b border-gray-50">
                      <td className="py-2">{u.username}</td>
                      <td className="py-2">{u.nickname || '-'}</td>
                      <td className="py-2">
                        <span className="px-2 py-0.5 rounded text-xs text-white"
                              style={{ backgroundColor: u.role === 'admin' ? '#1a5276' : '#7FB069' }}>
                          {u.role === 'admin' ? '管理员' : '普通用户'}
                        </span>
                      </td>
                    </tr>
                  ))}
                  {users.length === 0 && (
                    <tr><td colSpan={3} className="py-4 text-center text-gray-400">暂无用户</td></tr>
                  )}
                </tbody>
              </table>
            </div>

            {/* 曲库概览 */}
            <div className="card-flat">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-primary-500">🎵</span>
                <h3 className="font-bold text-primary-700">五音曲库</h3>
                <span className="text-xs text-gray-400 ml-auto">{tracks.length} 首</span>
              </div>
              <div className="grid grid-cols-2 gap-1.5 text-xs">
                {['徵', '角', '宫', '商', '羽'].map(tune => (
                  <div key={tune} className="flex items-center gap-1.5 px-2 py-1.5 rounded bg-green-50">
                    <span className="font-bold text-primary-600">{tune}音</span>
                    <span className="text-gray-500">{tracks.filter((t: any) => t.tune === tune).length} 首</span>
                  </div>
                ))}
              </div>
              <div className="text-right text-xs text-gray-400 mt-3">总计: {tracks.length} 首曲目</div>
            </div>

            {/* 疗愈方案管理 */}
            <div className="card-flat">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-primary-500">📝</span>
                <h3 className="font-bold text-primary-700">疗愈方案管理</h3>
              </div>
              <div className="grid grid-cols-2 gap-2 text-center text-sm">
                {[
                  { name: '稳态平和', n: 4, color: '#7FB069', strategy: '养护巩固' },
                  { name: '轻度失衡', n: 5, color: '#E6B85C', strategy: '调和疏导' },
                  { name: '中度失调', n: 3, color: '#E07A5F', strategy: '补泻兼施' },
                  { name: '重度偏颇', n: 3, color: '#C0392B', strategy: '专项峻补' },
                ].map(lv => (
                  <div key={lv.name} className="p-3 border border-gray-100 rounded-lg">
                    <div className="font-bold text-sm" style={{ color: lv.color }}>{lv.name}</div>
                    <div className="text-xl font-bold mt-1" style={{ color: lv.color }}>{lv.n}</div>
                    <div className="text-xs text-gray-400 mt-1">套</div>
                    <div className="text-xs text-gray-500 mt-1">{lv.strategy}</div>
                  </div>
                ))}
              </div>
              <div className="text-right text-xs text-gray-400 mt-3">总计: 15 套方案</div>
            </div>
          </div>

          {/* 科研数据管理 */}
          <h2 className="text-lg font-bold text-primary-700 mb-4 flex items-center gap-2 mt-6">
            <span>📊</span>科研数据管理
          </h2>
          <div className="card-flat">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-primary-500">🔬</span>
              <h3 className="font-bold text-primary-700">科研标准化数据集导出</h3>
            </div>
            <p className="text-sm text-gray-600 mb-3">
              导出全部用户的全部有效测评数据，匿名化处理，每行为一条测评记录。包含五维度同异反参数、态势度S值、失衡等级、核心情志等。可直接用于 SPSS / R / Python 统计分析。
            </p>
            <div className="flex flex-wrap items-center gap-3 text-sm">
              <span className="px-2 py-1 rounded bg-primary-50 text-primary-700">当前有效测评数: {dashboard?.valid_assessments || 0}</span>
              <span className="px-2 py-1 rounded bg-gray-50 text-gray-500">共 {dashboard?.assessments_count || 0} 条记录</span>
            </div>
            <div className="flex flex-wrap gap-2 mt-4">
              <a href="/api/research/export/all" target="_blank" className="btn-green-pill text-sm">
                📥 导出全部科研数据 (Excel)
              </a>
              <button onClick={handleBackup} className="btn-secondary text-sm">
                💾 数据备份 (SQLite)
              </button>
              <a href="/api/research/stats/overview" target="_blank" className="btn-secondary text-sm">
                📈 查看统计概览 (JSON)
              </a>
            </div>
          </div>

          {/* SPA 溯源日志 */}
          <h2 className="text-lg font-bold text-primary-700 mb-4 flex items-center gap-2 mt-6">
            <span>🔍</span>SPA演算溯源日志
          </h2>
          <div className="card-flat">
            <p className="text-sm text-gray-600 mb-3">
              赵克勤同异反集对分析完整演算轨迹。每条测评对应 5 条日志（喜怒思悲恐各一），记录同异反三元联系数 ā/b̄/c̄、态势度 S、失衡等级判定。
            </p>
            {auditLogs.length === 0 ? (
              <p className="text-sm text-gray-400 py-4">暂无日志（新测评提交后自动生成）</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="text-xs text-gray-400 border-b">
                    <tr>
                      <th className="text-left py-2">评测ID</th>
                      <th className="text-left py-2">步骤</th>
                      <th className="text-left py-2">演算详情</th>
                      <th className="text-left py-2">时间</th>
                    </tr>
                  </thead>
                  <tbody>
                    {auditLogs.map((log: any) => (
                      <tr key={log.id} className="border-b border-gray-50 hover:bg-gray-50">
                        <td className="py-2 font-mono">#{log.assessment_id}</td>
                        <td className="py-2">{log.step}</td>
                        <td className="py-2 font-mono text-xs">{log.detail}</td>
                        <td className="py-2 text-gray-400 text-xs">{log.time}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* 系统状态 */}
          <h2 className="text-lg font-bold text-primary-700 mb-4 flex items-center gap-2 mt-6">
            <span>💚</span>系统状态
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <SystemStatus icon="📊" name="SPA 算法" status="运行中" statusColor="#7FB069" />
            <SystemStatus icon="📝" name="问卷模块" status="运行中" statusColor="#7FB069" />
            <SystemStatus icon="🎵" name="音乐库" status="运行中" statusColor="#7FB069" />
            <SystemStatus icon="🗄️" name="数据库" status="运行中" statusColor="#7FB069" />
          </div>
        </>
      )}

      {/* 曲库管理 Tab */}
      {isAdmin === true && tab === 'tracks' && (
        <div className="card-flat">
          <h3 className="font-bold text-primary-700 mb-4">五音曲库管理</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-xs text-gray-400 border-b">
                <tr>
                  <th className="text-left py-2">ID</th>
                  <th className="text-left py-2">音律</th>
                  <th className="text-left py-2">曲名</th>
                  <th className="text-left py-2">五行</th>
                  <th className="text-left py-2">脏腑</th>
                  <th className="text-left py-2">情志</th>
                  <th className="text-left py-2">功效</th>
                </tr>
              </thead>
              <tbody>
                {tracks.map((t: any) => (
                  <tr key={t.id} className="border-b border-gray-50">
                    <td className="py-2 font-mono">{t.id}</td>
                    <td className="py-2 font-bold text-primary-600">{t.tune}音</td>
                    <td className="py-2">{t.name}</td>
                    <td className="py-2">{t.element}</td>
                    <td className="py-2">{t.organ}</td>
                    <td className="py-2">{t.emotion}</td>
                    <td className="py-2 text-xs">{t.effect}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 测评管理 Tab */}
      {isAdmin === true && tab === 'assessments' && assessments && (
        <div className="card-flat">
          <h3 className="font-bold text-primary-700 mb-4">测评数据管理 <span className="text-xs text-gray-400 ml-2">共 {assessments.total || assessments.items.length} 条</span></h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-xs text-gray-400 border-b">
                <tr>
                  <th className="text-left py-2">ID</th>
                  <th className="text-left py-2">用户</th>
                  <th className="text-left py-2">有效</th>
                  <th className="text-left py-2">时间</th>
                  <th className="text-left py-2">操作</th>
                </tr>
              </thead>
              <tbody>
                {assessments.items.map((a: any) => (
                  <tr key={a.id} className="border-b border-gray-50">
                    <td className="py-2 font-mono">#{a.id}</td>
                    <td className="py-2">{a.guest_id || `用户#${a.user_id}`}</td>
                    <td className="py-2">{a.is_valid ? <span className="text-green-600">有效</span> : <span className="text-red-500">{a.invalid_reason || '无效'}</span>}</td>
                    <td className="py-2 text-xs text-gray-400">{a.created_at}</td>
                    <td className="py-2">
                      <div className="flex gap-2 text-xs">
                        <Link to={`/analysis?assessment_id=${a.id}`} className="text-primary-600 hover:underline">查看</Link>
                        <button onClick={() => handleDelete(a.id)} className="text-red-500 hover:underline">删除</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 算法参数 Tab */}
      {isAdmin === true && tab === 'settings' && (
        <div className="card-flat">
          <h3 className="font-bold text-primary-700 mb-4">SPA算法参数配置</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-xs text-gray-400 border-b">
                <tr>
                  <th className="text-left py-2">参数键</th>
                  <th className="text-left py-2">当前值</th>
                  <th className="text-left py-2">说明</th>
                  <th className="text-left py-2">操作</th>
                </tr>
              </thead>
              <tbody>
                {settings.map((s: any) => (
                  <tr key={s.id} className="border-b border-gray-50">
                    <td className="py-2 font-mono text-xs">{s.key}</td>
                    <td className="py-2 font-bold text-primary-600">{s.value}</td>
                    <td className="py-2 text-xs text-gray-500">{s.description || ''}</td>
                    <td className="py-2">
                      <button onClick={() => {
                        const v = prompt('新值', s.value)
                        if (v) handleUpdateSetting(s.key, v)
                      }} className="text-primary-600 hover:underline text-xs">修改</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}