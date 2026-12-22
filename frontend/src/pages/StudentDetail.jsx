import { useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import { button } from '../components/Field.jsx'
import { request } from '../services/api.js'
import { Inbox } from './Chat.jsx'
import Report from './Report.jsx'

const types = ['Academic Improvement', 'Skill Improvement', 'Career Guidance', 'General']

export default function StudentDetail({ student: s, onSaved }) {
  const [projects, setProjects] = useState([])
  const [message, setMessage] = useState('')
  const [report, setReport] = useState(false)
  const r = s.readiness
  const d = s.details || {}

  useEffect(() => {
    setReport(false)
    request(`/students/${s.id}/portfolio`).then((x) => setProjects(x.projects)).catch(() => {})
  }, [s.id])

  async function send(e) {
    e.preventDefault()
    const form = e.target
    try {
      await request(`/students/${s.id}/feedback`, 'PUT', Object.fromEntries(new FormData(form)))
      form.reset()
      setMessage('Feedback saved')
      onSaved()
    } catch (err) { setMessage(err.message) }
  }

  if (report) return <Report student={s} projects={projects} onClose={() => setReport(false)} />
  return (
    <section className={`${card} space-y-4`}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-bold">{s.name} <small className="text-base font-normal">{s.email} | {s.phone}</small></h2>
        <button className={button} onClick={() => setReport(true)}>Student report</button>
      </div>
      <h3 className="font-bold">Academic details</h3>
      <p>{d.college || '-'} | {d.course || '-'} | Semester {d.semester || '-'} | Highest: {d.highest || '-'} | Currently: {d.currentEducation || '-'}</p>
      <p>10th {d.tenthPercent ?? '-'}% | 12th {d.twelfthPercent ?? '-'}% ({d.twelfthSubjects || '-'}){d.gradCourse && ` | Graduation: ${d.gradCourse} (${d.gradSubjects})`}</p>
      <p>CGPA <b>{s.profile.cgpa ?? '-'}</b> | Attendance <b className={s.profile.attendance < 75 ? 'text-alert' : ''}>{s.profile.attendance ?? '-'}%</b></p>
      <h3 className="font-bold">Semester-wise performance</h3>
      {Object.keys(s.semesters).length === 0 && <p>No semester results added by the student.</p>}
      {Object.entries(s.semesters).sort(([a], [b]) => a - b).map(([n, v]) => (
        <label key={n} className="block">Semester {n}: SGPA {v.sgpa} | Attendance {v.attendance}%
          <progress className="block w-full accent-violet-600" value={v.sgpa} max="10" /></label>
      ))}
      <h3 className="font-bold">Skill progress · {s.careerGoal || 'General assessment'}</h3>
      {r.gaps.map((g) => (
        <label key={g.id} className="block">{g.skill}: {g.score == null ? 'Not taken' : g.score + '%'} · Target {g.target}%
          <progress className="block w-full accent-violet-600" value={g.score ?? 0} max="100" />
          {g.review.length > 0 && <small>Review · {g.review.join(', ')}</small>}
        </label>
      ))}
      <h3 className="font-bold">Projects</h3>
      {projects.length === 0 && <p>No projects yet.</p>}
      {projects.map((p) => <p key={p.id}><b>{p.title}</b> ({p.tech}): {p.description} <a className="underline" href={p.github} target="_blank" rel="noreferrer">GitHub</a></p>)}
      <h3 className="font-bold">Progress history (CGPA tracking)</h3>
      {s.history.length === 0 && <p>No history yet.</p>}
      <ul>{[...s.history].reverse().map((h, i) => <li key={i}>{h.at.slice(0, 10)}: {h.goal || 'General'} {h.score}% | CGPA {h.cgpa ?? '-'} | attendance {h.attendance ?? '-'}%</li>)}</ul>
      <h3 className="font-bold">Career readiness</h3>
      <p>Readiness {r.score}% ({r.level}) | Dropout risk: <b className={r.risk.level === 'Low' ? '' : 'text-alert'}>{r.risk.level}</b></p>
      <p>Risk indicators: {r.risk.indicators.join('; ') || 'None'}</p>
      <p>Strengths: {r.strengths.join(', ') || '-'} | Weaknesses: {r.weaknesses.join(', ') || '-'}</p>
      <p>Suggestions: {r.tips.join(' ') || 'None'}</p>
      <form onSubmit={send} className="space-y-2">
        <h3 className="font-bold">Give feedback & guidance</h3>
        <select name="category" aria-label="Feedback type" className="rounded-lg border border-violet-200 px-3 py-2">{types.map((t) => <option key={t}>{t}</option>)}</select>
        <textarea name="feedback" required maxLength={1000} aria-label="Feedback" className="w-full rounded-lg border border-violet-200 p-2" />
        <button className={button}>Send feedback</button> <span aria-live="polite">{message}</span>
      </form>
      <h3 className="font-bold">Previous feedback</h3>
      {s.feedbackHistory.length === 0 && <p>None yet.</p>}
      <ul>{[...s.feedbackHistory].reverse().map((f, i) => <li key={i}>[{f.category || 'General'}] {f.text} <small>({f.mentor}, {f.at.slice(0, 10)})</small></li>)}</ul>
      <h3 className="font-bold">One-to-one chat</h3>
      <Inbox key={s.id} people={[s]} />
    </section>
  )
}
