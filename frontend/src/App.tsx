import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import Home from './pages/Home'
import Assessment from './pages/Assessment'
import Analysis from './pages/Analysis'
import Intervention from './pages/Intervention'
import Archive from './pages/Archive'
import Research from './pages/Research'
import Knowledge from './pages/Knowledge'
import Admin from './pages/Admin'
import { useScrollToTop } from './hooks/useScrollToTop'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col">
        <Navbar />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/assessment" element={<Assessment />} />
            <Route path="/analysis" element={<Analysis />} />
            <Route path="/intervention" element={<Intervention />} />
            <Route path="/archive" element={<Archive />} />
            <Route path="/research" element={<Research />} />
            <Route path="/knowledge" element={<Knowledge />} />
            <Route path="/admin" element={<Admin />} />
            <Route path="*" element={<Home />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  )
}

export default App
