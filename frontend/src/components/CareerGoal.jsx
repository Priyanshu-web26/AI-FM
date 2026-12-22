import { useState } from 'react'
import { ArrowRight, ChevronDown, Pencil, Sparkles, Target } from 'lucide-react'
import peak from '../assets/peak.svg'
import { request } from '../services/api.js'

export function ScoreRing({ score }) {
  return (
    <div className="relative grid size-32 shrink-0 place-items-center sm:size-40">
      <svg className="absolute inset-0 -rotate-90" viewBox="0 0 120 120" aria-hidden="true">
        <circle cx="60" cy="60" r="54" stroke="#ffffff38" strokeWidth="8" fill="none" />
        {score > 0 && <circle cx="60" cy="60" r="54" fill="none" pathLength="100" stroke="#75efd0" strokeWidth="8" strokeLinecap="round" strokeDasharray={`${score} 100`} />}
      </svg>
      <div className="text-center"><b className="text-3xl sm:text-4xl">{score}%</b><p className="text-xs font-semibold sm:text-sm">Readiness</p></div>
    </div>
  )
}

export default function CareerGoal({ user, onChange, go, compact = false }) {
  const { careerGoal: goal, careerGoals, readiness: r } = user
  const [edit, setEdit] = useState(false)
  const [choice, setChoice] = useState(goal || '')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const selected = careerGoals.find((g) => g.name === choice)

  async function save(event) {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      onChange(await request('/career-goal', 'PUT', { goal: choice }))
      setEdit(false)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const change = <button type="button" className={compact ? 'text-link' : 'flex items-center gap-1.5 text-sm text-violet-100 underline underline-offset-4 hover:text-white'}
    onClick={() => { setEdit(true); setChoice(goal); setError('') }}><Pencil size={13} /> Change goal</button>

  if (goal && !edit && compact) return (
    <section className="panel flex flex-wrap items-center justify-between gap-3 !py-4">
      <div className="flex items-center gap-3"><Target className="text-violet-600" />
        <div><p className="muted">Career goal</p><h2 className="text-lg font-bold">{goal}</h2></div>
      </div>
      {change}
    </section>
  )

  if (goal && !edit) return (
    <section className="goal-banner flex flex-wrap-reverse items-center justify-between gap-5 rounded-3xl p-6 text-white sm:p-8 xl:pr-16">
      <div>
        <div className="flex flex-wrap items-center gap-4"><span className="flex items-center gap-2 text-sm font-semibold text-violet-100"><Target size={18} /> Career goal</span>{change}</div>
        <h2 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">{goal}</h2>
        <p className="mt-1 text-violet-100">{r.completed} of {r.gaps.length} skills assessed · {r.completed ? r.level : 'Start your first assessment'}</p>
        <div className="mt-5 flex flex-wrap gap-3">
          <button className="on-purple" onClick={() => go('assess')}>{r.completed ? 'View assessments' : 'Assess skills'} <ArrowRight size={16} /></button>
          <button className="on-purple !bg-white/15 !text-white hover:!bg-white/25" onClick={() => go('coach')}><Sparkles size={16} /> Ask coach</button>
        </div>
      </div>
      <ScoreRing score={r.score} />
    </section>
  )

  return (
    <section className="goal-banner relative isolate overflow-hidden rounded-3xl p-6 text-white sm:p-8">
      <img src={peak} alt="" className="absolute right-0 bottom-0 -z-10 hidden w-[43%] max-w-lg xl:block" />
      <form className="max-w-xl space-y-4 xl:max-w-[60%]" onSubmit={save}>
        <p className="flex items-center gap-2 text-sm font-semibold text-violet-100"><Target size={18} /> Career planning</p>
        <div>
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">{goal ? 'Change your career goal' : 'Choose your career goal'}</h2>
          <p className="mt-2 max-w-md leading-relaxed text-violet-100">
            {goal ? 'Your saved scores stay with you. Skills shared by both roles count towards your new goal.' :
              'Pick a role to see which skills to practise, measure your readiness and get advice from your career coach.'}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <label className="relative min-w-0 grow basis-60">
            <span className="sr-only">Career goal</span>
            <select aria-label="Career goal" required disabled={saving} className="w-full appearance-none truncate rounded-xl bg-white px-4 py-3 pr-9 font-semibold text-[#29234d]"
              value={choice} onChange={(e) => setChoice(e.target.value)}>
              <option value="" disabled>Select a career goal</option>
              {careerGoals.map(({ name }) => <option key={name}>{name}</option>)}
            </select>
            <ChevronDown className="pointer-events-none absolute top-3.5 right-3 text-violet-600" size={19} />
          </label>
          <button className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#88efd8] px-5 py-3 font-bold text-[#1a2948] hover:bg-teal-100 disabled:opacity-65"
            disabled={!choice || saving || choice === goal}>{saving ? 'Saving…' : 'Save goal'}<ArrowRight size={17} /></button>
          {goal && <button type="button" className="px-2 text-sm underline" disabled={saving} onClick={() => setEdit(false)}>Cancel</button>}
        </div>
        {selected && <p aria-live="polite" className="text-sm text-violet-50">{selected.skills.join('  ·  ')}</p>}
        {error && <p role="alert" className="rounded-lg bg-white p-2 text-alert">{error}</p>}
      </form>
    </section>
  )
}
