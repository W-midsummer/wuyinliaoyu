import { useState } from 'react'
import api from '../api'

interface UserData {
  id: number
  username: string
  nickname: string
  role: string
  token: string
}

type Props = {
  onLogin: (user: UserData) => void
  onClose: () => void
}

export default function AuthModal({ onLogin, onClose }: Props) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [nickname, setNickname] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const endpoint = mode === 'login' ? '/auth/login' : '/auth/register'
      const body = mode === 'login'
        ? { username, password }
        : { username, password, nickname: nickname || username }

      const resp: any = await api.post(endpoint, body)
      const { token, user } = resp.data
      localStorage.setItem('wuyin_token', token)
      localStorage.setItem('wuyin_user', JSON.stringify(user))
      // 通知其他组件（如Admin页）刷新
      window.dispatchEvent(new Event('user-logged-in'))
      onLogin({ ...user, token })
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || '操作失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/40 backdrop-blur-sm" onClick={onClose}>
      <div className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-sm mx-4 animate-slide-up" onClick={e => e.stopPropagation()}>
        {/* 吉祥物 */}
        <div className="text-center mb-6">
          <img src="/mascot.jpg" alt="" className="w-16 h-16 mx-auto rounded-full" />
          <h2 className="text-xl font-bold text-primary-700 mt-2">
            {mode === 'login' ? '欢迎回来' : '注册账号'}
          </h2>
          <p className="text-xs text-gray-500 mt-1">
            {mode === 'login' ? '登录后查看您的测评记录' : '注册后享受个性化五音疗愈'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <input
              type="text"
              placeholder="用户名"
              value={username}
              onChange={e => setUsername(e.target.value)}
              className="w-full px-4 py-3 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
              required
              minLength={3}
            />
          </div>

          {mode === 'register' && (
            <div>
              <input
                type="text"
                placeholder="昵称（选填）"
                value={nickname}
                onChange={e => setNickname(e.target.value)}
                className="w-full px-4 py-3 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-primary-500"
              />
            </div>
          )}

          <div>
            <input
              type="password"
              placeholder="密码"
              value={password}
              onChange={e => setPassword(e.target.value)}
              className="w-full px-4 py-3 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
              required
              minLength={6}
            />
          </div>

          {error && (
            <div className="p-2 bg-red-50 text-red-600 text-sm rounded-lg">{error}</div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-primary-500 text-white rounded-full font-medium hover:bg-primary-600 transition-colors disabled:opacity-50"
          >
            {loading ? '处理中...' : mode === 'login' ? '登 录' : '注 册'}
          </button>
        </form>

        <div className="text-center mt-4">
          <button
            onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError('') }}
            className="text-sm text-primary-600 hover:underline"
          >
            {mode === 'login' ? '没有账号？立即注册' : '已有账号？去登录'}
          </button>
        </div>

        {/* 关闭 */}
        <button onClick={onClose} className="absolute top-4 right-4 text-gray-400 hover:text-gray-600 text-lg">✕</button>
      </div>
    </div>
  )
}
