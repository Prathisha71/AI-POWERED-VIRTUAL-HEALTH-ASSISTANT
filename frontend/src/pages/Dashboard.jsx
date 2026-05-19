import { useEffect, useState } from 'react'
import axios from '../services/api'
import { Line, Bar } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend } from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend)

function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get('/api/dashboard-stats').then((response) => {
      setData(response.data)
      setLoading(false)
    })
  }, [])

  if (loading) {
    return <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">Loading dashboard...</div>
  }

  const riskData = {
    labels: Object.keys(data.risk_distribution),
    datasets: [
      {
        label: 'Risk distribution',
        data: Object.values(data.risk_distribution),
        backgroundColor: ['#22c55e', '#f97316', '#ef4444']
      }
    ]
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-cyan-300 uppercase tracking-[0.3em] text-xs">Dashboard</p>
            <h2 className="mt-3 text-3xl font-semibold text-slate-50">Health analytics overview</h2>
            <p className="mt-2 text-slate-400">Track symptom trends, model predictions, and risk levels from your recent health activity.</p>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div className="rounded-3xl bg-slate-900/90 p-4 text-center shadow-inner">
              <p className="text-sm uppercase text-slate-400">Predictions</p>
              <p className="mt-3 text-3xl font-semibold text-slate-50">{data.total_predictions}</p>
            </div>
            <div className="rounded-3xl bg-slate-900/90 p-4 text-center shadow-inner">
              <p className="text-sm uppercase text-slate-400">Metrics</p>
              <p className="mt-3 text-3xl font-semibold text-slate-50">{data.total_metrics}</p>
            </div>
            <div className="rounded-3xl bg-slate-900/90 p-4 text-center shadow-inner">
              <p className="text-sm uppercase text-slate-400">Health score</p>
              <p className="mt-3 text-3xl font-semibold text-cyan-300">{data.health_score}</p>
            </div>
          </div>
        </div>
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.4fr_0.9fr]">
        <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
          <div className="flex items-center justify-between">
            <h3 className="text-xl font-semibold text-slate-100">Risk analytics</h3>
            <span className="rounded-full bg-cyan-500/15 px-3 py-1 text-sm text-cyan-200">Updated just now</span>
          </div>
          <div className="mt-6">
            <Bar data={riskData} options={{ responsive: true, plugins: { legend: { display: false } } }} />
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
            <h3 className="text-xl font-semibold text-slate-100">Latest predictions</h3>
            <ul className="mt-5 space-y-4">
              {data.recent_predictions.map((item) => (
                <li key={item.id} className="rounded-3xl bg-slate-900/80 p-4">
                  <p className="text-sm text-slate-400">{new Date(item.timestamp).toLocaleString()}</p>
                  <p className="mt-2 text-slate-100">Risk: <span className="font-semibold">{item.risk_level}</span></p>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
            <h3 className="text-xl font-semibold text-slate-100">Recent health metrics</h3>
            <div className="mt-5 space-y-3">
              {data.recent_metrics.map((metric) => (
                <div key={metric.id} className="rounded-3xl bg-slate-900/80 p-4">
                  <p className="text-sm text-slate-400">{new Date(metric.timestamp).toLocaleString()}</p>
                  <p className="mt-2 text-slate-100">HR: {metric.heart_rate} • BP: {metric.systolic_bp}/{metric.diastolic_bp}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}

export default Dashboard
