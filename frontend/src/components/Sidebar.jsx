import { NavLink } from 'react-router-dom'

const links = [
  { label: 'Dashboard', path: '/dashboard' },
  { label: 'Symptom Checker', path: '/symptom-checker' },
  { label: 'Chat Assistant', path: '/chat-assistant' },
  { label: 'Health Tracker', path: '/health-tracker' },
  { label: 'History', path: '/history' },
  { label: 'Recommendations', path: '/recommendations' }
]

function Sidebar() {
  return (
    <aside className="rounded-3xl border border-slate-700/70 bg-slate-950/90 p-6 shadow-glow backdrop-blur-xl">
      <div className="mb-8">
        <p className="text-sm uppercase tracking-[0.3em] text-cyan-300/80">Health Assistant</p>
        <h1 className="mt-4 text-3xl font-semibold text-slate-50">AI Virtual Health</h1>
        <p className="mt-3 text-slate-400">Analytics, insights, and intelligent recommendations in one place.</p>
      </div>
      <nav className="space-y-2">
        {links.map((link) => (
          <NavLink
            key={link.path}
            to={link.path}
            className={({ isActive }) =>
              `block rounded-2xl px-4 py-3 transition ${isActive ? 'bg-cyan-500/15 text-cyan-200' : 'text-slate-400 hover:bg-slate-800/80 hover:text-slate-100'}`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}

export default Sidebar
