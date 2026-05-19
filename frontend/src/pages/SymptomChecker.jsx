import { useState } from 'react'
import axios from '../services/api'

function SymptomChecker() {
  const [formData, setFormData] = useState({
    symptoms: '',
    age: 35,
    pregnancies: 0,
    glucose: 100,
    blood_pressure: 80,
    skin_thickness: 20,
    insulin: 80,
    bmi: 25,
    diabetes_pedigree_function: 0.5,
    cholesterol: 190,
    heart_rate: 75,
    thalach: 120,
    sleep_hours: 7,
    water_intake: 2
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
      const response = await axios.post('/api/predict-disease', formData)
      setResult(response.data)
    } catch (error) {
      setResult({ error: error.response?.data?.error || 'Prediction failed' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
        <div className="flex items-center justify-between gap-4">
          <div>
            <p className="text-cyan-300 uppercase tracking-[0.3em] text-xs">Symptom Checker</p>
            <h2 className="mt-3 text-3xl font-semibold text-slate-50">Predict diseases from symptoms and vitals</h2>
          </div>
          <p className="text-slate-400">Enter your symptoms and health metrics for an AI-generated risk estimate.</p>
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <form onSubmit={handleSubmit} className="space-y-5 rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
          <textarea
            name="symptoms"
            value={formData.symptoms}
            onChange={handleChange}
            placeholder="Describe your symptoms here"
            className="w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-4 text-slate-100 outline-none focus:border-cyan-400"
            rows="5"
          />

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block text-slate-200">Age<input name="age" type="number" value={formData.age} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Pregnancies<input name="pregnancies" type="number" value={formData.pregnancies} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Glucose<input name="glucose" type="number" value={formData.glucose} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Blood Pressure<input name="blood_pressure" type="number" value={formData.blood_pressure} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">BMI<input name="bmi" type="number" step="0.1" value={formData.bmi} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Cholesterol<input name="cholesterol" type="number" value={formData.cholesterol} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Heart Rate<input name="heart_rate" type="number" value={formData.heart_rate} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
            <label className="block text-slate-200">Sleep Hours<input name="sleep_hours" type="number" step="0.1" value={formData.sleep_hours} onChange={handleChange} className="mt-2 w-full rounded-3xl border border-slate-700 bg-slate-900/90 p-3 text-slate-100" /></label>
          </div>

          <button type="submit" className="inline-flex items-center justify-center rounded-3xl bg-cyan-500 px-6 py-3 font-semibold text-slate-950 transition hover:bg-cyan-400" disabled={loading}>
            {loading ? 'Analyzing...' : 'Run Prediction'}
          </button>
        </form>

        <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
          <h3 className="text-xl font-semibold text-slate-100">Prediction output</h3>
          <div className="mt-5 space-y-4">
            {result ? (
              result.error ? (
                <p className="text-rose-300">{result.error}</p>
              ) : (
                <div className="space-y-3">
                  <p className="text-slate-300">Risk level: <strong className="text-white">{result.risk_level}</strong></p>
                  <p className="text-slate-300">Confidence: <strong className="text-white">{result.confidence}</strong></p>
                  <p className="text-slate-300">Recommendations:</p>
                  <ul className="list-disc space-y-2 pl-5 text-slate-400">
                    {result.recommendations?.map((item, index) => <li key={index}>{item}</li>)}
                  </ul>
                </div>
              )
            ) : (
              <p className="text-slate-400">Complete the form and submit to see disease risk predictions.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default SymptomChecker
