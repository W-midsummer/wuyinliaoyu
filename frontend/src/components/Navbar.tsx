import { Link, useLocation } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Mascot from './Mascot'
import AuthModal from './AuthModal'

const NAV_ITEMS = [
  { path: '/', label: '首页', icon: '🏠' },
  { path: '/assessment', label: '情志测评', icon: '📋' },
  { path: '/intervention', label: '智能音疗', icon: '🎵' },
  { path: '/archive', label: '个人档案', icon: '📁' },
  { path: '/knowledge', label: '理论科普', icon: '📚' },
  { path: '/admin', label: '后台管理', icon: '⚙️' },
]

interface UserInfo {
  id: number
  username: string
  nickname: string
  role: string
  token: string
}

export default function Navbar() {
  const location = useLocation()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [showAuth, setShowAuth] = useState(false)
  const [user, setUser] = useState<UserInfo | null>(null)
  const [dropdown, setDropdown] = useState(false)

  // 页面加载时从localStorage恢复用户状态
  useEffect(() => {
    const saved = localStorage.getItem('wuyin_user')
    const token = localStorage.getItem('wuyin_token')
    if (saved && token) {
      try {
        const parsed = JSON.parse(saved)
        setUser({ ...parsed, token })
      } catch {}
    }
  }, [])

  const handleLogin = (userData: UserInfo) => {
    setUser(userData)
    setShowAuth(false)
  }

  const handleLogout = () => {
    setUser(null)
    setDropdown(false)
    localStorage.removeItem('wuyin_token')
    localStorage.removeItem('wuyin_user')
    window.dispatchEvent(new Event('user-logged-in'))  // 让Admin页检测到登出
  }

  return (
    <>
      <div className="top-decoration h-1.5"></div>

      <header className="sticky top-0 z-50 bg-cream-50/95 backdrop-blur-md shadow-sm border-b border-primary-100/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center gap-3">
              <Mascot size={48} animated={false} />
              <div className="flex items-baseline gap-1">
                <h1 className="text-xl font-bold text-primary-600 font-serif" style={{ fontFamily: '"Songti SC", SimSun, serif' }}>
                  五音疗愈
                </h1>
                <span className="text-xs text-gray-400">· SPA</span>
              </div>
            </Link>

            {/* Desktop Nav */}
            <nav className="hidden md:flex items-center gap-1">
              {NAV_ITEMS.map(item => {
                const active = location.pathname === item.path
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`px-4 py-2 text-sm font-medium transition-colors relative ${
                      active
                        ? 'text-primary-600'
                        : 'text-gray-600 hover:text-primary-600'
                    }`}
                  >
                    <span className="mr-1">{item.icon}</span>
                    {item.label}
                    {active && (
                      <span className="absolute bottom-0 left-1/2 transform -translate-x-1/2 w-1/2 h-0.5 bg-primary-500 rounded-full"></span>
                    )}
                  </Link>
                )
              })}
            </nav>

            {/* Auth Button (Desktop) */}
            <div className="hidden md:block relative">
              {user ? (
                <div>
                  <button
                    onClick={() => setDropdown(!dropdown)}
                    className="flex items-center gap-2 px-4 py-2 bg-primary-50 text-primary-700 rounded-full text-sm font-medium hover:bg-primary-100 transition-colors"
                  >
                    <span>👤</span>
                    <span>{user.nickname || user.username}</span>
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7"/>
                    </svg>
                  </button>
                  {dropdown && (
                    <div className="absolute right-0 mt-2 w-48 bg-white rounded-xl shadow-xl border border-gray-100 py-1 z-50">
                      <div className="px-4 py-2 border-b border-gray-50">
                        <div className="text-sm font-medium text-gray-800">{user.nickname || user.username}</div>
                        <div className="text-xs text-gray-500">{user.role === 'admin' ? '管理员' : '普通用户'}</div>
                      </div>
                      <Link
                        to="/archive"
                        onClick={() => setDropdown(false)}
                        className="block px-4 py-2 text-sm text-gray-700 hover:bg-primary-50"
                      >
                        📁 我的档案
                      </Link>
                      <Link
                        to="/assessment"
                        onClick={() => setDropdown(false)}
                        className="block px-4 py-2 text-sm text-gray-700 hover:bg-primary-50"
                      >
                        📋 开始测评
                      </Link>
                      <button
                        onClick={handleLogout}
                        className="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50"
                      >
                        🚪 退出登录
                      </button>
                    </div>
                  )}
                </div>
              ) : (
                <button
                  onClick={() => setShowAuth(true)}
                  className="px-5 py-2 bg-primary-500 text-white rounded-full text-sm font-medium shadow-sm hover:bg-primary-600 transition-colors flex items-center gap-1"
                >
                  <span>→</span>
                  <span>登录/注册</span>
                </button>
              )}
            </div>

            {/* Mobile menu button */}
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="md:hidden p-2 rounded-md text-gray-600 hover:bg-primary-50"
            >
              <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                {mobileOpen ? (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12"/>
                ) : (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16"/>
                )}
              </svg>
            </button>
          </div>

          {/* Mobile Nav */}
          {mobileOpen && (
            <div className="md:hidden pb-4">
              <div className="grid grid-cols-3 gap-2 mb-3">
                {NAV_ITEMS.map(item => {
                  const active = location.pathname === item.path
                  return (
                    <Link
                      key={item.path}
                      to={item.path}
                      onClick={() => setMobileOpen(false)}
                      className={`px-3 py-2 rounded-lg text-sm font-medium text-center ${
                        active ? 'bg-primary-500 text-white' : 'bg-primary-50 text-primary-700'
                      }`}
                    >
                      <div>{item.icon}</div>
                      <div className="text-xs mt-1">{item.label}</div>
                    </Link>
                  )
                })}
              </div>
              {user ? (
                <div className="space-y-2">
                  <div className="text-sm font-medium text-center text-gray-700 mb-2">
                    👤 {user.nickname || user.username}
                  </div>
                  <button
                    onClick={() => { handleLogout(); setMobileOpen(false) }}
                    className="w-full py-2 border-2 border-red-300 text-red-600 rounded-full text-sm font-medium hover:bg-red-50"
                  >
                    退出登录
                  </button>
                </div>
              ) : (
                <button
                  onClick={() => { setShowAuth(true); setMobileOpen(false) }}
                  className="w-full py-2 bg-primary-500 text-white rounded-full text-sm font-medium"
                >
                  → 登录/注册
                </button>
              )}
            </div>
          )}
        </div>
      </header>

      {/* 登录/注册弹窗 */}
      {showAuth && (
        <AuthModal
          onLogin={handleLogin}
          onClose={() => setShowAuth(false)}
        />
      )}
    </>
  )
}
