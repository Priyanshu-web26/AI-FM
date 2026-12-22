import { useEffect, useRef, useState } from 'react'
import { ArrowRight, MessagesSquare, Send, Sparkles, Trash2 } from 'lucide-react'
import { request } from '../services/api.js'

const prompts = ['Which skills should I improve?', 'Give me a 7-day plan', 'Suggest a project', 'Explain my readiness score', 'Ask an interview question']

const providers = {
  gemini: 'Google Gemini',
  openai: 'OpenAI',
  qwen: 'Qwen',
}
const replyLabels = { gemini: 'Gemini', ai: 'OpenAI', qwen: 'Local AI', notice: 'Coach notice' }
const fallbackMessages = {
  quota: 'Gemini has reached a rate or usage limit.',
  configuration: 'The server could not connect with its current Gemini settings.',
  unavailable: 'Gemini is temporarily unavailable.',
}

function CoachReply({ text }) {
  // React escapes all text. Code examples are never interpreted as HTML.
  return text.split(/```(?:[a-zA-Z0-9_+-]+)?\n?/).map((section, index) => index % 2
    ? <pre className="my-2 overflow-x-auto rounded-xl bg-[#231947] p-3 text-sm text-white" key={index}><code>{section.trimEnd()}</code></pre>
    : <span key={index}>{section.split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((part, i) =>
        part.startsWith('**') ? <b key={i}>{part.slice(2, -2)}</b> :
        part.startsWith('`') ? <code key={i} className="font-mono text-sm">{part.slice(1, -1)}</code> : part)}</span>)
}

export default function CareerCoach({ user, go, draft }) {
  const [turns, setTurns] = useState([])
  const [provider, setProvider] = useState('guide')
  const aiEnabled = provider !== 'guide'
  const cloudCoach = provider === 'gemini' || provider === 'openai'
  const last = turns.at(-1)
  const [status, setStatus] = useState('loading')
  const [error, setError] = useState('')
  const [text, setText] = useState(draft)
  const [attempt, setAttempt] = useState(0)
  const log = useRef(null)
  const path = '/career-chat?goal=' + encodeURIComponent(user.careerGoal)
  const busy = status !== 'ready'
  const r = user.readiness

  useEffect(() => {
    let active = true
    setStatus('loading')
    setError('')
    request(path).then((data) => {
      if (!active) return
      setTurns(data.turns)
      setProvider(data.provider)
      setStatus('ready')
    }).catch((e) => { if (active) { setError(e.message); setStatus('failed') } })
    return () => { active = false }
  }, [path, attempt])

  useEffect(() => {
    if (log.current) log.current.scrollTop = log.current.scrollHeight
  }, [turns, status])

  async function send(value) {
    const message = value.trim()
    if (!message || busy) return
    setError('')
    setStatus('sending')
    setText(message)
    try {
      const turn = await request(path, 'POST', { message })
      setTurns((list) => [...list, turn].slice(-12))
      setText('')
    } catch (e) { setError(e.message) } finally { setStatus('ready') }
  }

  async function clear() {
    if (!window.confirm('Delete this conversation for ' + user.careerGoal + '?')) return
    setStatus('clearing')
    try {
      await request(path, 'DELETE')
      setTurns([])
      setError('')
    } catch (e) { setError(e.message) } finally { setStatus('ready') }
  }

  return (
    <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_280px]">
      <section className="panel min-w-0 space-y-4">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <span className="rounded-xl bg-violet-100 p-2.5 text-violet-700"><Sparkles size={22} /></span>
          <div className="flex-1">
            <h2 className="font-bold">{status === 'loading' ? 'Connecting…' : aiEnabled ? 'AI career coach' : 'Local career guide'}</h2>
            <p className="muted">{provider === 'qwen' ? 'Qwen · Local AI and skill guide' : cloudCoach ? `${providers[provider]} · Personalised with your goal and scores` : 'Skill plans, projects & interview practice'}</p>
          </div>
          {turns.length > 0 && <button className="rounded-lg p-2 text-slate-600 hover:bg-violet-50" disabled={busy} aria-label="Clear conversation" title="Clear conversation" onClick={clear}><Trash2 size={18} /></button>}
        </div>
        <div ref={log} role="log" aria-label="Career conversation" className="max-h-[45dvh] min-h-40 space-y-4 overflow-y-auto pr-1 text-[15px] leading-relaxed whitespace-pre-wrap wrap-anywhere">
          <div className="max-w-[92%] rounded-2xl rounded-tl-sm bg-[#f2efff] p-4">
            You’re aiming for <b>{user.careerGoal}</b>. {r.weaknesses.length ? `Let’s work on ${r.weaknesses[0]} first.` :
              r.completed ? `You’ve met the target in ${r.strengths.length} skills.` : 'We can start with a study plan or your first assessment.'} What would you like help with?
          </div>
          {turns.map((turn, i) => (
            <div key={i} className="space-y-4">
              <p className="ml-auto w-fit max-w-[90%] rounded-2xl rounded-tr-sm bg-[#6340d8] px-4 py-3 text-white">{turn.question}</p>
              <div className="w-fit max-w-[94%] rounded-2xl rounded-tl-sm bg-[#f2efff] px-4 py-3">
                <p className="mb-1 text-xs font-bold text-violet-700">{replyLabels[turn.mode] || 'Local guide'}</p>
                <CoachReply text={turn.reply} />
              </div>
            </div>
          ))}
          {status === 'sending' && <><p className="text-right text-violet-800">{text}</p><p>{provider === 'qwen' ? 'Thinking… Local AI may take a few seconds.' : 'Thinking…'}</p></>}
        </div>
        {last?.mode === 'local' && aiEnabled && <p className="muted" role="status">
          {fallbackMessages[last.fallbackReason] || 'AI was unavailable for that message.'} The local guide answered instead.
        </p>}
        {error && <div role="alert" className="text-sm text-alert">{error} {status === 'failed' && <button className="underline" onClick={() => setAttempt(attempt + 1)}>Retry</button>}</div>}
        <div className="flex flex-wrap gap-2">
          {prompts.map((prompt) => <button key={prompt} className="rounded-full border border-violet-200 px-3 py-1.5 text-left text-xs font-semibold text-violet-800 hover:bg-violet-50 disabled:opacity-50" disabled={busy} onClick={() => send(prompt)}>{prompt}</button>)}
        </div>
        <form className="flex items-end gap-2 rounded-2xl border border-violet-200 p-2 focus-within:border-violet-500" onSubmit={(e) => { e.preventDefault(); send(text) }}>
          <textarea className="min-w-0 flex-1 resize-none p-2 outline-none" aria-label="Message career coach"
            rows={2} maxLength={1000} placeholder="Ask in English or Hinglish…" value={text} disabled={busy}
            onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(text) } }}
            onChange={(e) => setText(e.target.value)} />
          <button className="primary !p-3" aria-label="Send" disabled={busy || !text.trim()}><Send size={18} /></button>
        </form>
        <p className="text-xs leading-relaxed text-slate-500">Last 12 exchanges saved per goal. {provider === 'qwen' ? 'AI runs on the StudentPulse server. Check important advice.' : cloudCoach ? `Your question, recent messages, goal and skill results are sent to ${providers[provider]}.` : 'Local mode covers common career questions.'} Avoid sharing private details.</p>
      </section>
      <section className="panel space-y-4">
        <h2 className="flex items-center gap-2 font-bold"><MessagesSquare size={18} /> Your progress</h2>
        <p className="text-2xl font-bold text-violet-700">{r.score}% ready</p>
        {r.gaps.map((g) => <div key={g.id} className="flex justify-between gap-3 text-sm"><span>{g.skill}</span>
          <b className={g.gap ? 'text-amber-800' : 'text-slate-600'}>{g.score == null ? '—' : g.score + '%'}</b></div>)}
        <button className="text-link" onClick={() => go('assess')}>View assessments <ArrowRight size={16} /></button>
      </section>
    </div>
  )
}
