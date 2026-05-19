import { Route, Routes } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import Dashboard from './pages/Dashboard'
import SymptomChecker from './pages/SymptomChecker'
import ChatAssistant from './pages/ChatAssistant'
import HealthTracker from './pages/HealthTracker'
import History from './pages/History'
import Recommendations from './pages/Recommendations'
import Sidebar from './components/Sidebar'

function App() {
  return (
    <div className="min-h-screen text-slate-100">
      <div className="grid grid-cols-1 xl:grid-cols-[280px_1fr] gap-6 p-6 xl:p-8">
        <Sidebar />
        <main className="space-y-6">
          <AnimatePresence mode="wait">
            <motion.div
              key={window.location.pathname}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.35 }}
            >
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/symptom-checker" element={<SymptomChecker />} />
                <Route path="/chat-assistant" element={<ChatAssistant />} />
                <Route path="/health-tracker" element={<HealthTracker />} />
                <Route path="/history" element={<History />} />
                <Route path="/recommendations" element={<Recommendations />} />
              </Routes>
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  )
}

export default App
