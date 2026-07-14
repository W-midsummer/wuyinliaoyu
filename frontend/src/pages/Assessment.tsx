import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getQuestionsGrouped, submitAssessment } from '../api'
import { DIMENSIONS } from '../types'
import { getGuestId } from '../utils'
import Mascot from '../components/Mascot'

export default function Assessment() {
  const navigate = useNavigate()
  const [step, setStep] = useState<'intro' | 'doing' | 'submitting'>('intro')
  const [groups, setGroups] = useState<any[]>([])
  const [currentDim, setCurrentDim] = useState(0)
  const [answers, setAnswers] = useState<Record<number, number>>({})
  const [error, setError] = useState('')

  useEffect(() => {
    getQuestionsGrouped().then(r => setGroups(r))
  }, [])

  const startTest = () => {
    setStep('doing')
    setCurrentDim(0)
  }

  const handleAnswer = (qid: number, val: number) => {
    setAnswers(prev => ({ ...prev, [qid]: val }))
  }

  const submitTest = async () => {
    if (Object.keys(answers).length < 50) {
      setError(`还有 ${50 - Object.keys(answers).length} 题未作答`)
      return
    }
    setError('')
    setStep('submitting')
    try {
      const allQs = groups.flatMap(g => g.items)
      allQs.sort((a: any, b: any) => a.id - b.id)
      const ansArr = allQs.map((q: any) => answers[q.id])
      const result = await submitAssessment({
        answers: ansArr,
        guest_id: getGuestId()
      })
      navigate(`/analysis?assessment_id=${result.data.assessment_id}`)
    } catch (e: any) {
      setError(e?.response?.data?.message || '提交失败')
      setStep('doing')
    }
  }

  if (step === 'intro') {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12 fade-in">
        <div className="text-center mb-8">
          <div className="flex justify-center mb-4">
            <Mascot size={80} />
          </div>
          <h1 className="page-title page-title-decoration">五志情志测评</h1>
          <p className="page-subtitle">基于同异反SPA模型，请根据真实感受作答</p>
        </div>

        <div className="card-flat mb-6">
          <h3 className="font-bold text-primary-700 mb-3">📋 量表说明</h3>
          <p className="text-sm text-gray-600 leading-relaxed">
            本量表基于中医五志理论（喜、怒、思、悲、恐），结合现代临床心理测量学标准修订而成。
            整合传统七情维度，剔除维度交叉、语义偏差、非情志相关题目，严格筛选、优化题目结构，
            最终形成五维度、每维度10题的标准化评定量表，具备良好的内容效度与区分度。
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          <div className="card-flat">
            <h4 className="font-bold mb-2 text-primary-700 text-sm">📊 评分标准</h4>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>1 = 非常不符合</li>
              <li>2 = 比较不符合</li>
              <li>3 = 难以确定</li>
              <li>4 = 比较符合</li>
              <li>5 = 非常符合</li>
            </ul>
          </div>
          <div className="card-flat">
            <h4 className="font-bold mb-2 text-primary-700 text-sm">🎯 适用范围</h4>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• 中医情志辨证</li>
              <li>• 心理健康筛查</li>
              <li>• 身心状态评估</li>
              <li>• 亚健康与临床辅助测评</li>
            </ul>
          </div>
        </div>

        <div className="card-flat mb-6 bg-yellow-50 border-yellow-200">
          <h4 className="font-bold text-yellow-800 mb-2">⚠️ 作答注意事项</h4>
          <ul className="text-sm text-gray-700 space-y-1">
            <li>• 请在安静环境下独立作答，每题选择最符合自己的选项</li>
            <li>• 全部满分或全部低分将被系统判定为无效问卷</li>
            <li>• 测评时长约 8-10 分钟，作答期间自动保存进度</li>
          </ul>
        </div>

        <button onClick={startTest} className="btn-green-pill w-full text-base py-3">
          我已了解，开始测评 →
        </button>
      </div>
    )
  }

  if (step === 'submitting') {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-4">
        <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-500 rounded-full animate-spin"></div>
        <p className="text-primary-700 font-medium">正在运行SPA同异反分析模型...</p>
        <p className="text-sm text-gray-500">计算五志态势度S值，匹配五音处方</p>
      </div>
    )
  }

  const currentGroup = groups[currentDim]
  const dimInfo = currentGroup ? DIMENSIONS[currentGroup.dimension as keyof typeof DIMENSIONS] : null
  const totalAnswered = Object.keys(answers).length

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 fade-in">
      {/* 标题 */}
      <div className="text-center mb-6">
        <h1 className="page-title">五志情志测评</h1>
        <p className="page-subtitle">基于同异反SPA模型，请根据真实感受作答</p>
      </div>

      {/* 进度条 */}
      <div className="mb-6 card-flat">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-gray-600">
            维度 {currentDim + 1} / 5 · <span className="font-bold text-primary-600">{currentGroup?.name}</span>
          </span>
          <span className="text-sm text-primary-700 font-medium">
            已答 {totalAnswered} / 50
          </span>
        </div>
        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-primary-400 to-primary-500 transition-all duration-300"
            style={{ width: `${(totalAnswered / 50) * 100}%` }}
          />
        </div>
      </div>

      {/* 维度标识 - 绿色装饰线 */}
      {currentGroup && (
        <div className="mb-4">
          <h2 className="text-xl font-bold text-primary-700 inline-block border-b-2 border-primary-500 pb-1">
            {currentGroup.name}志 · {dimInfo?.tune}音（{dimInfo?.organ}）
          </h2>
          <p className="text-sm text-gray-500 mt-2">
            {currentGroup.dimension === 'xi' && '请根据最近两周的感受，为以下描述打分（1=完全不符合，5=完全符合）'}
            {currentGroup.dimension === 'nu' && '评估您日常的情绪反应'}
            {currentGroup.dimension === 'si' && '评估您的思虑与反刍程度'}
            {currentGroup.dimension === 'bei' && '评估您的情志低落程度'}
            {currentGroup.dimension === 'kong' && '评估您的恐惧与不安程度'}
          </p>
        </div>
      )}

      {/* 题目列表 - 横向布局，右侧5个圆角数字按钮 */}
      <div className="space-y-2">
        {currentGroup?.items.map((q: any, idx: number) => (
          <div key={q.id} className="card-flat py-3 px-4">
            <div className="flex items-center justify-between gap-4">
              <p className="text-sm text-gray-800 flex-1">
                <span className="font-bold text-primary-600 mr-2">{idx + 1}.</span>
                {q.content}
              </p>
              <div className="flex gap-1.5 flex-shrink-0">
                {[1, 2, 3, 4, 5].map(val => (
                  <button
                    key={val}
                    onClick={() => handleAnswer(q.id, val)}
                    className={`choice-btn ${answers[q.id] === val ? 'active' : ''}`}
                  >
                    {val}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>

      {error && (
        <div className="mt-4 p-3 bg-red-50 text-red-700 border border-red-200 rounded-lg text-sm">
          {error}
        </div>
      )}

      {/* 操作按钮 */}
      <div className="mt-6 flex gap-3">
        {currentDim > 0 && (
          <button
            onClick={() => setCurrentDim(c => c - 1)}
            className="btn-secondary"
          >
            ← 上一维度
          </button>
        )}
        {currentDim < 4 ? (
          <button
            onClick={() => setCurrentDim(c => c + 1)}
            className="btn-green-pill flex-1"
          >
            下一维度 →
          </button>
        ) : (
          <button
            onClick={submitTest}
            className="btn-green-pill flex-1"
          >
            提交测评，生成SPA报告
          </button>
        )}
      </div>
    </div>
  )
}
