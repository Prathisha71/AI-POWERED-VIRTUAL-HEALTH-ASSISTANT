import { useEffect, useState } from 'react'
import axios from '../services/api'

function History() {
  const [history, setHistory] = useState(null)

  useEffect(() => {
    axios.get('/api/history').then((response) => {
      setHistory(response.data)
    })
  }, [])

  if (!history) {
    return <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">Loading history...</div>
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
        <div>
          <p className="text-cyan-300 uppercase tracking-[0.3em] text-xs">History</p>
          <h2 className="mt-3 text-3xl font-semibold text-slate-50">Recorded health sessions</h2>
          <p className="mt-2 text-slate-400">Review previous predictions, tracked metrics, and AI conversations.</p>
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-2">
        <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
          <h3 className="text-xl font-semibold text-slate-100">Prediction history</h3>
          <div className="mt-4 space-y-4">
            {history.patient_history.map((item) => (
              <div key={item.id} className="rounded-3xl bg-slate-900/80 p-4">
                <p className="text-slate-400 text-xs">{new Date(item.timestamp).toLocaleString()}</p>
                <p className="mt-2 text-slate-100">Risk: {item.risk_level}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
          <h3 className="text-xl font-semibold text-slate-100">Health metric history</h3>
          <div className="mt-4 space-y-4">
            {history.metric_history.map((metric) => (
              <div key={metric.id} className="rounded-3xl bg-slate-900/80 p-4">
                <p className="text-slate-400 text-xs">{new Date(metric.timestamp).toLocaleString()}</p>
                <p className="mt-2 text-slate-100">HR {metric.heart_rate}, BP {metric.systolic_bp}/{metric.diastolic_bp}, Sleep {metric.sleep_hours}h</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
        <h3 className="text-xl font-semibold text-slate-100">Chat history</h3>
        <div className="mt-4 space-y-4">
          {history.chat_history.map((chat, index) => (
            <div key={index} className="rounded-3xl bg-slate-900/80 p-4">
              <p className="text-slate-400 text-xs">{new Date(chat.timestamp).toLocaleString()}</p>
              <p className="mt-2 text-slate-200">You: {chat.user_message}</p>
              <p className="mt-1 text-slate-300">Assistant: {chat.bot_response}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

export default History
