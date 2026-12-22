import StatusRow from '../components/StatusRow.jsx'
import { useHealth } from '../hooks/useHealth.js'

const dbText = {
  connected: 'Connected to SQLite',
  not_configured: 'SQLite database is not configured',
  disconnected: 'Cannot reach Atlas. Check the URI, password and IP access list',
}

export default function Home() {
  const { loading, data, check } = useHealth()
  const db = data?.database
  return (
    <main className="mx-auto max-w-xl px-6 py-16">
      <h1 className="text-4xl font-bold">StudentPulse AI</h1>
      <p className="mt-2 text-slate-600">Student success, skills and career readiness.</p>
      <svg viewBox="0 0 400 60" className={`my-8 w-full ${data ? 'text-pulse' : 'text-slate-300'}`} aria-hidden="true">
        <path d="M0 30H140L158 8L182 52L200 18L214 30H400" fill="none" stroke="currentColor" strokeWidth="3" />
      </svg>
      <h2 className="text-xl font-bold">System check</h2>
      <ul className="divide-y divide-slate-200" aria-live="polite">
        <StatusRow name="React frontend" ok detail="Running" />
        <StatusRow name="Flask API" ok={!!data} loading={loading}
          detail={data ? 'Responding' : 'Not reachable. Start the backend on port 5000'} />
        <StatusRow name="Database" ok={db === 'connected'} loading={loading}
          detail={dbText[db] ?? 'Unknown until the API responds'} />
      </ul>
      <button onClick={check} disabled={loading}
        className="mt-8 rounded-lg bg-ink px-5 py-3 font-bold text-white disabled:opacity-50">
        Check again
      </button>
    </main>
  )
}
