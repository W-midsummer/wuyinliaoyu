export default function Footer() {
  return (
    <footer className="bg-primary-800 text-white mt-16">
      <div className="max-w-6xl mx-auto px-4 py-10">
        <div className="text-center mb-6">
          <div className="inline-flex items-baseline gap-2">
            <span className="text-2xl font-bold" style={{ fontFamily: '"Songti SC", SimSun, serif' }}>
              🌿 五音疗愈
            </span>
            <span className="text-sm text-primary-200">· SPA</span>
          </div>
          <p className="text-primary-200 text-sm mt-3">
            基于同异反SPA模型的中医五志五音疗愈数字化干预系统
          </p>
          <p className="text-primary-300 text-xs mt-1">
            数理可溯源 · 辨证可量化 · 干预可精准 · 数据可科研
          </p>
        </div>
        <div className="flex justify-center gap-6 text-xs text-primary-300 mt-4">
          <a href="#" className="hover:text-white">关于我们</a>
          <a href="#" className="hover:text-white">学术文献</a>
          <a href="#" className="hover:text-white">合作联系</a>
          <a href="#" className="hover:text-white">隐私保护</a>
        </div>
        <div className="text-center text-xs text-primary-400 mt-4">
          © 2026 五志五音疗愈系统 · 仅供科研与健康调理参考
        </div>
      </div>
    </footer>
  )
}
