import { useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import Field, { button } from '../components/Field.jsx'
import { request } from '../services/api.js'

const split = (t) => t.split(',').map((s) => s.trim()).filter(Boolean)
const unique = (list) => [...new Map(list.map((s) => [s.toLowerCase(), s])).values()]
const area = 'mt-1 w-full rounded-lg border border-slate-300 p-2 font-normal'

function makeSummary(user, projects, skills, role) {
  const d = user.details || {}
  const who = [d.course && `${d.course} student`, d.college && `at ${d.college}`].filter(Boolean).join(' ') || 'Student'
  const parts = [`${who}${user.profile.cgpa != null ? ` with a CGPA of ${user.profile.cgpa}` : ''}.`]
  if (skills.length) parts.push(`Skilled in ${skills.slice(0, 6).join(', ')}.`)
  if (projects.length) parts.push(`Built ${projects.length} project${projects.length > 1 ? 's' : ''}, including ${projects[0].title}.`)
  parts.push(role ? `Looking for a ${role} role where I can apply my skills and keep learning.` : 'Looking for an opportunity to apply my skills and keep learning.')
  return parts.join(' ')
}

export default function ResumeBuilder({ user, onChange }) {
  const saved = user.resume || {}
  const [projects, setProjects] = useState([])
  const [certs, setCerts] = useState([])
  const [form, setForm] = useState({ targetRole: saved.targetRole ?? user.careerGoal ?? '', linkedin: saved.linkedin || '',
    skills: saved.skills || '', achievements: saved.achievements || '', summary: saved.summary || '' })
  const [message, setMessage] = useState('')
  useEffect(() => { request('/portfolio').then((x) => { setProjects(x.projects); setCerts(x.certificates) }).catch(() => {}) }, [])
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })
  const skills = unique([...split(form.skills), ...projects.flatMap((p) => split(p.tech))])
  const d = user.details || {}
  const p = user.profile || {}
  const checks = [['Professional summary', form.summary.length > 30], ['3 or more skills', skills.length >= 3],
    ['At least 1 project with GitHub link', projects.length > 0], ['Education details filled', !!d.college],
    ['A certificate', certs.length > 0], ['LinkedIn profile link', !!form.linkedin], ['Target role chosen', !!form.targetRole]]
  const strength = Math.round(checks.filter(([, ok]) => ok).length / checks.length * 100)

  async function save(e) {
    e.preventDefault()
    try {
      onChange(await request('/resume', 'PUT', form))
      setMessage('Saved')
    } catch (err) { setMessage(err.message) }
  }

  return (
    <section id="resume-builder" className="grid gap-6 lg:grid-cols-2">
      <form onSubmit={save} className={`${card} space-y-3`}>
        <h2 className="text-xl font-bold">Resume Builder</h2>
        <p className="text-sm text-slate-600">Your profile, projects and certificates are filled in automatically. The summary is written from your data with a template, not by an AI model.</p>
        <Field label="Target role" name="targetRole" list="roles" value={form.targetRole} onChange={set('targetRole')} />
        <datalist id="roles">{user.careerGoals.map(({ name }) => <option key={name} value={name} />)}</datalist>
        <Field label="LinkedIn link (optional)" name="linkedin" type="url" value={form.linkedin} onChange={set('linkedin')} />
        <Field label="Skills (comma separated)" name="skills" value={form.skills} onChange={set('skills')} placeholder="e.g. SQL, Python, Excel" />
        <label className="block text-sm font-bold">Professional summary
          <textarea name="summary" rows={4} maxLength={600} value={form.summary} onChange={set('summary')} className={area} />
        </label>
        <button type="button" className="underline" onClick={() => setForm({ ...form, summary: makeSummary(user, projects, skills, form.targetRole) })}>Generate summary</button>
        <label className="block text-sm font-bold">Achievements (one per line)
          <textarea name="achievements" rows={3} maxLength={800} value={form.achievements} onChange={set('achievements')} className={area} />
        </label>
        <div className="flex flex-wrap items-center gap-4">
          <button className={button}>Save resume</button>
          <button type="button" className={button} onClick={() => window.print()}>Download PDF</button>
          <span aria-live="polite">{message}</span>
        </div>
        <h3 className="font-bold">Resume strength: {strength}%</h3>
        <ul>{checks.map(([label, ok]) => <li key={label}>{ok ? '✅' : '⬜'} {label}</li>)}</ul>
      </form>
      <article id="resume" className={`${card} space-y-3 text-sm`}>
        <header className="border-b border-slate-300 pb-2">
          <h2 className="text-2xl font-bold">{user.name}</h2>
          <p>{[user.email, user.phone, form.linkedin].filter(Boolean).join(' | ')}</p>
          {form.targetRole && <p className="font-bold text-violet-700">{form.targetRole}</p>}
        </header>
        {form.summary && <><h3 className="font-bold uppercase">Summary</h3><p>{form.summary}</p></>}
        <h3 className="font-bold uppercase">Education</h3>
        {d.course && <p>{d.course}, {d.college} (Semester {d.semester}){p.cgpa != null && ` | CGPA ${p.cgpa}`}</p>}
        {d.gradCourse && <p>{d.gradCourse} ({d.gradSubjects})</p>}
        {d.twelfthPercent != null && <p>12th: {d.twelfthPercent}% ({d.twelfthSubjects})</p>}
        {d.tenthPercent != null && <p>10th: {d.tenthPercent}%</p>}
        {!d.course && <p>Fill My Profile & Academics to add education.</p>}
        {skills.length > 0 && <><h3 className="font-bold uppercase">Skills</h3><p>{skills.join(', ')}</p></>}
        {projects.length > 0 && <h3 className="font-bold uppercase">Projects</h3>}
        {projects.map((x) => <p key={x.id}><b>{x.title}</b> ({x.tech}): {x.description} {x.github}</p>)}
        {certs.length > 0 && <><h3 className="font-bold uppercase">Certifications</h3><ul>{certs.map((c) => <li key={c.id}>{c.name}</li>)}</ul></>}
        {form.achievements && <><h3 className="font-bold uppercase">Achievements</h3><ul>{form.achievements.split('\n').filter(Boolean).map((a, i) => <li key={i}>{a}</li>)}</ul></>}
      </article>
    </section>
  )
}
