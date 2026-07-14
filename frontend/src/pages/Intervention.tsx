import { useEffect, useRef, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { getPrescription, getTracks, getCompositePatterns, recordListening } from '../api'
import { DIMENSIONS } from '../types'
import { getGuestId } from '../utils'

export default function Intervention() {
  const [params] = useSearchParams()
  const assessmentId = params.get('assessment_id')
  const [prescription, setPrescription] = useState<any>(null)
  const [compositePatterns, setCompositePatterns] = useState<any[]>([])
  const [tracks, setTracks] = useState<any[]>([])
  const [playing, setPlaying] = useState<number | null>(null)
  const [currentTime, setCurrentTime] = useState(0)
  const [trackDuration] = useState(199) // 03:19
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const audioCtxRef = useRef<AudioContext | null>(null)
  const oscRef = useRef<OscillatorNode | null>(null)
  const gainRef = useRef<GainNode | null>(null)
  const timerRef = useRef<any>(null)

  // 五音对应频率（基于C宫调，徵角宫商羽）
  const tuneFreq: Record<string, number> = {
    '徵': 392,  // G4
    '角': 329,  // E4
    '宫': 261,  // C4
    '商': 293,  // D4
    '羽': 220,  // A3
  }

  const startTone = (tune: string) => {
    try {
      if (!audioCtxRef.current) {
        audioCtxRef.current = new (window.AudioContext || (window as any).webkitAudioContext)()
      }
      const ctx = audioCtxRef.current
      if (ctx.state === 'suspended') ctx.resume()
      const osc = ctx.createOscillator()
      const gain = ctx.createGain()
      osc.type = 'sine'
      osc.frequency.value = tuneFreq[tune] || 261
      gain.gain.setValueAtTime(0, ctx.currentTime)
      gain.gain.linearRampToValueAtTime(0.12, ctx.currentTime + 0.5)
      osc.connect(gain).connect(ctx.destination)
      osc.start()
      oscRef.current = osc
      gainRef.current = gain
    } catch (e) {
      console.warn('Web Audio 启动失败:', e)
    }
  }

  const stopTone = () => {
    try {
      if (oscRef.current && gainRef.current && audioCtxRef.current) {
        const ctx = audioCtxRef.current
        gainRef.current.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.3)
        oscRef.current.stop(ctx.currentTime + 0.3)
        oscRef.current = null
        gainRef.current = null
      }
    } catch {}
  }

  useEffect(() => {
    if (assessmentId) {
      getPrescription(Number(assessmentId)).then(r => setPrescription(r.data))
    }
    getCompositePatterns().then(r => setCompositePatterns(r.data))
    getTracks().then(r => setTracks(r.data))
  }, [assessmentId])

  const playTrack = (track: any) => {
    if (playing === track.id) {
      setPlaying(null)
      setCurrentTime(0)
      clearInterval(timerRef.current)
      stopTone()
      return
    }
    setPlaying(track.id)
    setCurrentTime(0)
    // 真播音
    if (track.tune) startTone(track.tune)
    if (prescription) {
      recordListening({
        prescription_id: prescription.id,
        track_id: track.id,
        duration_minutes: 1,
        completed: false,
        guest_id: getGuestId()
      }).catch(() => {})
    }
    timerRef.current = setInterval(() => {
      setCurrentTime(t => {
        if (t >= trackDuration) {
          clearInterval(timerRef.current)
          setPlaying(null)
          stopTone()
          return 0
        }
        return t + 1
      })
    }, 1000)
  }

  // 组件卸载时清理
  useEffect(() => {
    return () => {
      clearInterval(timerRef.current)
      stopTone()
      if (audioCtxRef.current) audioCtxRef.current.close().catch(() => {})
    }
  }, [])
  useEffect(() => {
    return () => clearInterval(timerRef.current)
  }, [])

  const formatTime = (s: number) => {
    const m = Math.floor(s / 60)
    const sec = s % 60
    return `${m.toString().padStart(2, '0')}:${sec.toString().padStart(2, '0')}`
  }

  if (!assessmentId) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12 text-center">
        <h2 className="text-xl font-bold text-primary-700 mb-4">请先完成测评</h2>
        <Link to="/assessment" className="btn-green-pill">前往测评 →</Link>
      </div>
    )
  }

  if (!prescription) {
    return <div className="text-center py-12 text-primary-600">加载中...</div>
  }

  const mainTune = prescription.main_tune
  const auxTune = prescription.aux_tune
  const primaryTuneInfo = mainTune ? Object.values(DIMENSIONS).find(d => d.tune === mainTune) : null

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 fade-in">
      {/* 标题 */}
      <div className="text-center mb-8">
        <h1 className="page-title page-title-decoration">SPA 五音疗愈方案</h1>
        <p className="page-subtitle">基于 SPA 模型生成的个性化音乐干预方案</p>
      </div>

      {/* 处方核心信息 - 大字五行属性表 */}
      {primaryTuneInfo && (
        <div className="card-flat mb-6 flex items-center gap-6">
          <div
            className="w-24 h-24 rounded-full flex items-center justify-center text-4xl font-bold text-white flex-shrink-0"
            style={{ backgroundColor: primaryTuneInfo.color }}
          >
            {primaryTuneInfo.tune}
          </div>
          <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-3 text-sm">
            <div>
              <div className="text-xs text-gray-400">五行</div>
              <div className="font-medium">{primaryTuneInfo.element} · {primaryTuneInfo.emotion === '喜' ? '肝' : primaryTuneInfo.emotion === '怒' ? '心' : primaryTuneInfo.emotion === '思' ? '脾' : primaryTuneInfo.emotion === '悲' ? '肺' : '肾'}</div>
            </div>
            <div>
              <div className="text-xs text-gray-400">对应脏腑</div>
              <div className="font-medium">{primaryTuneInfo.organ}</div>
            </div>
            <div>
              <div className="text-xs text-gray-400">疗愈方向</div>
              <div className="font-medium text-primary-700">
                {prescription.notes?.includes('疏') ? '疏肝解郁、调畅气机' :
                 prescription.notes?.includes('健脾') ? '健脾理气、宁心定志' :
                 prescription.notes?.includes('宣肺') ? '宣肺解郁、提振情志' :
                 prescription.notes?.includes('滋肾') ? '滋肾固神、平复惊怯' :
                 prescription.notes?.includes('补益') ? '补益心气、提振情志' :
                 '平衡阴阳、调和情志'}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* SPA 辨证结果 */}
      <div className="card-flat mb-6">
        <div className="flex items-center gap-2 mb-3">
          <span className="text-primary-500">🌿</span>
          <h2 className="font-bold text-primary-700">SPA 辨证结果</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
          <div className="text-sm">
            <div className="text-xs text-gray-400">当前主要情志</div>
            <div className="text-lg font-bold text-primary-700">
              {DIMENSIONS[prescription.main_tune as any]?.emotion || '怒'}志
            </div>
          </div>
          <div className="text-sm">
            <div className="text-xs text-gray-400">推荐方向</div>
            <div className="text-lg font-bold text-primary-700">{prescription.notes?.split('，')[0] || '疏肝解郁·调畅情志'}</div>
          </div>
        </div>
        {prescription.composite_pattern && (
          <div className="mt-3 p-2 bg-red-50 border border-red-200 rounded text-sm text-red-700">
            ⚠️ 检测到复合证型: <strong>{prescription.composite_pattern}</strong>
          </div>
        )}
      </div>

      {/* 专属疗愈音乐 - 播放器 */}
      <div className="card-flat mb-6">
        <div className="flex items-center gap-2 mb-3">
          <span className="text-primary-500">🎵</span>
          <h2 className="font-bold text-primary-700">专属疗愈音乐</h2>
        </div>
        {prescription.main_track && (
          <div className="mt-3">
            <div className="flex items-center justify-between mb-2">
              <div className="font-medium">
                {prescription.main_track.name}
                <span className="ml-2 px-2 py-0.5 bg-primary-100 text-primary-700 text-xs rounded">{prescription.main_tune}音</span>
              </div>
              <div className="text-sm text-gray-500 font-mono">
                {formatTime(currentTime)} / {formatTime(trackDuration)}
              </div>
            </div>
            <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden mb-4">
              <div
                className="h-full bg-primary-500 transition-all"
                style={{ width: `${(currentTime / trackDuration) * 100}%` }}
              ></div>
            </div>
            <div className="flex items-center justify-center gap-4">
              <button className="w-10 h-10 rounded-full border-2 border-primary-500 text-primary-500 flex items-center justify-center hover:bg-primary-50">
                ⏮
              </button>
              <button
                onClick={() => prescription.main_track && playTrack({ id: 0, ...prescription.main_track })}
                className="w-14 h-14 rounded-full bg-primary-500 text-white flex items-center justify-center text-2xl shadow-lg hover:bg-primary-600 transition-colors"
              >
                {playing === 0 ? '⏸' : '▶'}
              </button>
              <button className="w-10 h-10 rounded-full border-2 border-primary-500 text-primary-500 flex items-center justify-center hover:bg-primary-50">
                ⏭
              </button>
            </div>
            <div className="text-center text-xs text-gray-400 mt-2">点击播放按钮开始聆听</div>
          </div>
        )}
      </div>

      {/* 每日建议 */}
      <div className="card-flat mb-6">
        <div className="flex items-center gap-2 mb-3">
          <span className="text-primary-500">⏰</span>
          <h2 className="font-bold text-primary-700">每日建议</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-3">
          <div className="flex items-center gap-3">
            <span className="text-2xl">🌿</span>
            <div>
              <div className="text-xs text-gray-400">频次</div>
              <div className="font-medium">每日 1-2 次</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-2xl">⏱️</span>
            <div>
              <div className="text-xs text-gray-400">时长</div>
              <div className="font-medium">每次 20-30 分钟</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-2xl">📅</span>
            <div>
              <div className="text-xs text-gray-400">疗程</div>
              <div className="font-medium">4 周一个疗程</div>
            </div>
          </div>
        </div>
        {prescription.notes && (
          <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded text-sm text-gray-700">
            💡 {prescription.notes}
          </div>
        )}
      </div>

      {/* 操作按钮 */}
      <div className="flex flex-wrap gap-3 mb-6">
        <Link to={`/analysis?assessment_id=${assessmentId}`} className="btn-secondary text-sm">
          📊 查看SPA详细分析
        </Link>
        <a href={`/api/archive/export/prescription-pdf/${assessmentId}`} target="_blank" className="btn-green-pill text-sm">
          🎵 下载处方报告
        </a>
        <a href={`/api/archive/export/pdf-popular/${assessmentId}`} target="_blank" className="btn-secondary text-sm">
          🌿 通俗版报告
        </a>
        <a href={`/api/archive/export/pdf/${assessmentId}`} target="_blank" className="btn-secondary text-sm">
          📄 学术版报告
        </a>
      </div>

      {/* 复合证型配伍说明 */}
      <div className="card-flat">
        <div className="flex items-center gap-2 mb-3">
          <span className="text-primary-500">🧬</span>
          <h2 className="font-bold text-primary-700">复合情志配伍规则</h2>
        </div>
        <p className="text-sm text-gray-500 mb-4">基于五行生克，针对多维度同时失衡，按主音+辅音加权配伍：</p>
        <div className="space-y-2">
          {compositePatterns.map((p, i) => (
            <div key={i} className="p-3 border border-gray-100 rounded-lg hover:border-primary-200 transition-colors">
              <div className="flex items-center gap-2 mb-1">
                <span className="font-bold text-primary-700">{p.name}</span>
                <span className="text-xs text-gray-400">({p.condition})</span>
                <span className="ml-auto text-sm font-mono text-primary-600">{p.ratio}</span>
              </div>
              <p className="text-sm text-gray-600">
                {p.main_tune}({p.main_track}) + {p.aux_tune}({p.aux_track}) — {p.logic}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
