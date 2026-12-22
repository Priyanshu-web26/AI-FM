import { Inbox } from './Chat'
import { useCallback, useEffect, useState } from 'react'
import { card, Stats } from '../components/Dashboard.jsx'
import { button } from '../components/Field.jsx'
import { request } from '../services/api.js'
import Classrooms from './Classrooms.jsx'
import MentorProfile from './MentorProfile.jsx'
import StudentDetail from './StudentDetail.jsx'

const DAY = 86400000

export default function Mentor({ user, onChange, view }) {
  const [students, setStudents] = useState([])
  const [requests, setRequests] = useState([])
  const [news, setNews] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [query, setQuery] = useState('')
  const [note, setNote] = useState('')
  const load = useCallback(() => {
    request('/students').then(setStudents).catch(() => {})
    request('/requests').then(setRequests).catch(() => {})
  }, [])
  useEffect(() => { load(); request('/announcements').then(setNews).catch(() => {}) }, [load, view])

  const answer = (id, status) => request(`/requests/${id}`, 'PUT', { status }).then(load)
  async function announce(e) {
    e.preventDefault()
    try {
      await request('/mentor/announcements', 'POST', { text: e.target.text.value })
      e.target.reset()
      setNote('Sent to your connected students')
    } catch (err) { setNote(err.message) }
  }

  const avg = students.length ? Math.round(students.reduce((n, s) => n + s.readiness.score, 0) / students.length) : 0
  const atRisk = students.filter((s) => s.readiness.risk.level !== 'Low')
  const noFeedback = students.filter((s) => !s.feedbackHistory.length)
  const active = students.filter((s) => s.history.length && Date.now() - new Date(s.history.at(-1).at) < 30 * DAY)
  const activities = students.flatMap((s) => s.history.map((h) => ({ at: h.at, text: `${s.name} updated progress (score ${h.score}%)` })))
    .sort((a, b) => b.at.localeCompare(a.at)).slice(0, 6)
  const selected = students.find((s) => s.id === selectedId)
  const shown = students.filter((s) => s.name.toLowerCase().includes(query)).sort((a, b) => a.readiness.score - b.readiness.score)
  const pending = requests.filter((r) => r.status === 'pending')

  return (
    <>
      {view === 'top' && <>
      <Stats items={[['Assigned students', students.length], ['Active (30 days)', active.length],
        ['Students at risk', atRisk.length], ['Average performance', `${avg}%`], ['Pending feedback', noFeedback.length]]} />
      <section id="activity" className={`${card} grid gap-6 lg:grid-cols-2`}>
        <div><h2 className="text-xl font-bold">Recent activities</h2>
          {activities.length ? <ul>{activities.map((a, i) => <li key={i}>{a.at.slice(0, 10)}: {a.text}</li>)}</ul> : <p>No activity yet.</p>}</div>
        <div><h2 className="text-xl font-bold">Connection requests</h2>
          {requests.length === 0 && <p>No requests yet.</p>}
          {requests.map((r) => (
            <p key={r.id} className="py-1">{r.student}: <b className="capitalize">{r.status}</b>{' '}
              {r.status === 'pending' && <><button className={button} onClick={() => answer(r.id, 'accepted')}>Accept</button>{' '}
                <button className="underline" onClick={() => answer(r.id, 'rejected')}>Reject</button></>}</p>
          ))}</div>
      </section>
      </>}
      {view === 'classrooms' && <Classrooms onChanged={load} />}
      {view === 'students' && <>
      <section id="students" className={`${card} overflow-x-auto`}>
        <input placeholder="Search student..." aria-label="Search student" onChange={(e) => setQuery(e.target.value.toLowerCase())}
          className="float-right rounded-lg border border-violet-200 px-3 py-1" />
        <h2 className="text-xl font-bold">My Students & Performance Monitoring</h2>
        {students.length === 0 && <p className="mt-2">No assigned students yet. Students appear here after you accept their connection request.</p>}
        {students.length > 0 && (
          <table className="mt-3 w-full text-left">
            <thead><tr><th>Student</th><th>CGPA</th><th>Attendance</th><th>Readiness</th><th>vs average</th><th>Risk</th><th /></tr></thead>
            <tbody>
              {shown.map((s) => (
                <tr key={s.id} className="border-t border-violet-100">
                  <td className="py-2">{s.name}</td><td>{s.profile.cgpa ?? '-'}</td>
                  <td className={s.profile.attendance < 75 ? 'font-bold text-alert' : ''}>{s.profile.attendance ?? '-'}%</td>
                  <td>{s.readiness.score}%</td><td>{s.readiness.score - avg >= 0 ? '+' : ''}{s.readiness.score - avg}</td>
                  <td className={s.readiness.risk.level === 'Low' ? '' : 'font-bold text-alert'}>{s.readiness.risk.level}{s.readiness.risk.level !== 'Low' && ' (weak)'}</td>
                  <td><button className="underline" onClick={() => { setSelectedId(s.id); location.hash = 'detail' }}>View</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
      <div id="detail">{selected && <StudentDetail student={selected} onSaved={load} />}</div>
      </>}
      {view === 'communication' && (
      <section id="communication" className={`${card} space-y-2`}>
        <h2 className="text-xl font-bold">Send announcement to my students</h2>
        <form onSubmit={announce} className="space-y-2">
          <textarea name="text" required maxLength={500} aria-label="Announcement" className="w-full rounded-lg border border-violet-200 p-2" />
          <button className={button}>Send</button> <span aria-live="polite">{note}</span>
        </form>
        <Inbox people={students}/>
      </section>)}
      {view === 'notifications' && (
      <section id="notifications" className={`${card} grid gap-6 lg:grid-cols-4`}>
        <div><h2 className="font-bold">New assignments</h2>{pending.length ? <ul>{pending.map((r) => <li key={r.id}>{r.student} requested to connect</li>)}</ul> : <p>None.</p>}</div>
        <div><h2 className="font-bold">Profile updates</h2>{activities.length ? <ul>{activities.slice(0, 3).map((a, i) => <li key={i}>{a.text}</li>)}</ul> : <p>None.</p>}</div>
        <div><h2 className="font-bold">Pending feedback</h2>{noFeedback.length ? <ul>{noFeedback.map((s) => <li key={s.id}>{s.name}</li>)}</ul> : <p>None.</p>}</div>
        <div><h2 className="font-bold">Admin announcements</h2>{news.length ? <ul>{news.map((n, i) => <li key={i}>{n.text}</li>)}</ul> : <p>None.</p>}</div>
      </section>)}
      {view === 'mentor-profile' && <MentorProfile user={user} onChange={onChange} />}
    </>
  )
}
