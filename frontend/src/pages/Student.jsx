import Interview from './Interview'
import { useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import Field, { button } from '../components/Field.jsx'
import { request } from '../services/api.js'
import Assessment from './Assessment.jsx'
import CareerGoal from '../components/CareerGoal.jsx'
import CareerCoach from './CareerCoach.jsx'
import CareerAnalysis, { Overview } from './CareerAnalysis.jsx'
import Classroom from './Classroom.jsx'
import MentorSupport from './MentorSupport.jsx'
import Notifications from './Notifications.jsx'
import ResumeBuilder from './ResumeBuilder.jsx'
import ProfileDetails from './ProfileDetails.jsx'
import Projects from './Projects.jsx'

export default function Student({ user, onChange, view, go }) {
  const [message, setMessage] = useState('')
  const { profile, careerGoal } = user
  const [draft, setDraft] = useState('')
  const shared = { user, onChange, go, ask(skill) {
    setDraft(skill ? `Give me a 7-day plan for ${skill}` : 'Give me a 7-day plan')
    go('coach')
  } }

  useEffect(() => {
    setDraft('')
  }, [view])

  async function save(e) {
    e.preventDefault()
    try {
      onChange(await request('/profile', 'PUT', Object.fromEntries(new FormData(e.target))))
      setMessage('Saved')
    } catch (err) { setMessage(err.message) }
  }

  return (
    <>
      {['top', 'details', 'career', 'assess', 'coach', 'interview'].includes(view) &&
        <CareerGoal key={view + careerGoal} {...shared} compact={!['top', 'career'].includes(view)} />}
      {view === 'top' && <Overview {...shared} />}
      {view === 'career' && (careerGoal || user.readiness.completed > 0) && <CareerAnalysis {...shared} />}
      {view === 'assess' && (careerGoal || user.readiness.completed > 0) && <Assessment key={careerGoal} {...shared} />}
      {view === 'coach' && careerGoal && <CareerCoach key={careerGoal} user={user} go={go} draft={draft} />}
      {view === 'interview' && careerGoal && <Interview key={careerGoal} goal={careerGoal} />}
      {view === 'notifications' && <Notifications user={user} />}
      {view === 'details' && <>
      <ProfileDetails user={user} onChange={onChange} />
      <form id="profile" onSubmit={save} className={`${card} grid gap-4 sm:grid-cols-3 sm:items-end`}>
        <Field label="CGPA (out of 10)" name="cgpa" type="number" step="0.01" min="0" max="10" defaultValue={profile.cgpa} required />
        <Field label="Attendance %" name="attendance" type="number" step="0.1" min="0" max="100" defaultValue={profile.attendance} required />
        <div><button className={button}>Save marks</button><p aria-live="polite">{message}</p></div>
      </form>
      <SemesterForm semesters={user.semesters} onChange={onChange} />
      </>}
      {view === 'portfolio' && <Projects onChange={onChange} />}
      {view === 'classroom' && <Classroom />}
      {view === 'resume' && <ResumeBuilder user={user} onChange={onChange} />}
      {view === 'mentor-support' && <MentorSupport user={user} />}
      {view === 'messages' && <MentorSupport messages user={user} />}
    </>
  )
}

function SemesterForm({ semesters, onChange }) {
  const [message, setMessage] = useState('')
  async function save(e) {
    e.preventDefault()
    try {
      onChange(await request('/semesters', 'PUT', Object.fromEntries(new FormData(e.target))))
      setMessage('Semester saved')
    } catch (err) { setMessage(err.message) }
  }
  return (
    <form onSubmit={save} className={`${card} grid gap-4 sm:grid-cols-4 sm:items-end`}>
      <h2 className="text-xl font-bold sm:col-span-4">Semester-wise results</h2>
      <label className="block text-sm font-bold">Semester
        <select name="semester" required className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal">
          {Array.from({ length: 12 }, (_, i) => <option key={i + 1}>{i + 1}</option>)}
        </select></label>
      <Field label="SGPA" name="sgpa" type="number" step="0.01" min="0" max="10" required />
      <Field label="Attendance %" name="attendance" type="number" step="0.1" min="0" max="100" required />
      <button className={button}>Save semester</button>
      <p className="sm:col-span-4" aria-live="polite">{message}
        {Object.entries(semesters).sort(([a], [b]) => a - b).map(([n, v]) => ` | Sem ${n}: SGPA ${v.sgpa}, ${v.attendance}%`)}</p>
    </form>
  )
}
