import { useState } from 'react'
import axios from '../services/api'

function ChatAssistant() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSend = async () => {
    if (!message.trim()) {
      return
    }
    const userMessage = { role: 'user', content: message }
    setMessages((prev) => [...prev, userMessage])
    setLoading(true)

    try {
      const response = await axios.post('/api/chat', { message })
      setMessages((prev) => [...prev, { role: 'bot', content: response.data.response }])
      setMessage('')
    } catch (error) {
      setMessages((prev) => [...prev, { role: 'bot', content: 'Sorry, I could not answer that right now.' }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-8 shadow-glow">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="text-cyan-300 uppercase tracking-[0.3em] text-xs">Chat Assistant</p>
            <h2 className="mt-3 text-3xl font-semibold text-slate-50">Talk to your AI health coach</h2>
          </div>
          <p className="text-slate-400 max-w-xl">Ask about symptoms, prevention advice, wellness tips, or risk factors and get a contextual response.</p>
        </div>
      </section>

      <div className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow">
        <div className="space-y-4">
          {messages.length === 0 ? (
            <p className="text-slate-400">Start the conversation by asking a health question.</p>
          ) : (
            messages.map((msg, index) => (
              <div key={index} className={`rounded-3xl p-4 ${msg.role === 'user' ? 'bg-slate-900 text-cyan-200 self-end' : 'bg-slate-800 text-slate-100'}`}>
                <p>{msg.content}</p>
              </div>
            ))
          )}
        </div>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <input
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Type a health question..."
            className="min-w-0 flex-1 rounded-3xl border border-slate-700 bg-slate-900/90 p-4 text-slate-100 outline-none focus:border-cyan-400"
          />
          <button
            onClick={handleSend}
            className="rounded-3xl bg-cyan-500 px-6 py-4 font-semibold text-slate-950 transition hover:bg-cyan-400"
            disabled={loading}
          >
            {loading ? 'Sending...' : 'Send'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default ChatAssistant
