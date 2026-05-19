import { useState } from 'react'
import axios from '../services/api'

function HealthTracker() {
  const [formData, setFormData] = useState({
    patient_id: '',
    heart_rate: 74,
    systolic_bp: 120,
    diastolic_bp: 78,
    sugar_level: 98,
    bmi: 24.5,
    water_intake: 2,
    sleep_hours: 7,
    activity_minutes: 35
  })
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleChange = (event) => {
    const { name, value } = event.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setLoading(true)
    try {
      const response = await axios.post('/api/health-metrics', formData)
      setResult(response.data)
    } catch (error) {
      setResult({ error: 'Could not record metrics.' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
        <div>
          <p className="text-cyan-300 uppercase tracking-[0.3em] text-xs">Health Tracker</p>
          <h2 className="mt-3 text-3xl font-semibold text-slate-50">Log daily vitals and monitor trends</h2>
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <form onSubmit={handleSubmit} className="space-y-5 rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block text-slate-200">Patient ID<input name="patient_id" value={formData.patient_id} onChange={handleChange} placeholder="Optional" className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Heart Rate<input name="heart_rate" type="number" value={formData.heart_rate} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Systolic BP<input name="systolic_bp" type="number" value={formData.systolic_bp} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Diastolic BP<input name="diastolic_bp" type="number" value={formData.diastolic_bp} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Sugar Level<input name="sugar_level" type="number" value={formData.sugar_level} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">BMI<input name="bmi" type="number" step="0.1" value={formData.bmi} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Water Intake (L)<input name="water_intake" type="number" step="0.1" value={formData.water_intake} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Sleep Hours<input name="sleep_hours" type="number" step="0.1" value={formData.sleep_hours} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Activity Minutes<input name="activity_minutes" type="number" value={formData.activity_minutes} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
          </div>
          <button className="rounded-3xl bg-cyan-500 px-6 py-3 font-semibold text-slate-950 transition hover:bg-cyan-400" disabled={loading}>
            {loading ? 'Saving metrics...' : 'Save Metrics'}
          </button>
        </form>

        <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
          <h3 className="text-xl font-semibold text-slate-100">Latest health summary</h3>
          {result ? (
            <div className="mt-5 space-y-3 text-slate-300">
              <p>Risk level: <strong className="text-white">{result.risk_analysis.risk_level}</strong></p>
              <p>Risk score: <strong className="text-white">{result.risk_analysis.risk_score}</strong></p>
              <div>
                <p className="text-slate-200">Recommendations</p>
                <ul className="list-disc pl-5 text-slate-400">
                  {result.recommendations.map((item, idx) => <li key={idx}>{item}</li>)}
                </ul>
              </div>
            </div>
          ) : (
            <p className="mt-5 text-slate-400">Submit current biometrics to generate a personalized risk assessment.</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default HealthTracker
