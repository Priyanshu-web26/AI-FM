import { useCallback, useEffect, useState } from 'react'
import { button } from '../components/Field.jsx'
import { card, Distribution, Stats } from '../components/Dashboard.jsx'
import { request } from '../services/api.js'

export default function Admin({ view }) {
  const [users, setUsers] = useState([])
  const [error, setError] = useState('')
  const [note, setNote] = useState('')
  const load = useCallback(() => request('/admin/users').then(setUsers).catch((e) => setError(e.message)), [])
  useEffect(() => { load() }, [load, view])
  const students = users.filter((u) => u.role === 'student')
  const mentors = users.filter((u) => u.role === 'mentor')

  async function decide(id, status) {
    try {
      await request(`/admin/mentors/${id}/status`, 'PUT', { status })
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  async function announce(e) {
    e.preventDefault()
    try {
      await request('/admin/announcements', 'POST', { text: e.target.text.value })
      e.target.reset()
      setNote('Announcement sent to all users')
    } catch (err) { setError(err.message) }
  }

  async function openDocument(docId) {
    const res = await fetch(`/api/admin/documents/${docId}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } })
    if (!res.ok) return setError('Document not found')
    window.open(URL.createObjectURL(await res.blob()), '_blank')
  }

  return (
    <>
      {error && <p role="alert" className="text-alert">{error}</p>}
      {view === 'top' && <Stats items={[['Total students', students.length], ['Total mentors', mentors.length],
        ['Pending verification', mentors.filter((m) => m.status !== 'approved' && m.status !== 'rejected').length],
        ['Ready students', students.filter((s) => s.readiness.level === 'Ready').length]]} />}
      {view === 'announce' && (
      <form onSubmit={announce} className={`${card} space-y-2`}>
        <h2 className="text-xl font-bold">Announcement</h2>
        <textarea name="text" required maxLength={500} aria-label="Announcement" className="w-full rounded-lg border border-violet-200 p-2" />
        <button className={button}>Send to everyone</button> <span aria-live="polite">{note}</span>
      </form>)}
      {view === 'verification' && (
      <section id="verification" className={`${card} overflow-x-auto`}>
        <h2 className="text-xl font-bold">Mentor verification</h2>
        {mentors.length === 0 && <p className="mt-2">No mentors have registered yet.</p>}
        <table className="mt-3 w-full text-left">
          <tbody>
            {mentors.map((m) => (
              <tr key={m.id} className="border-t border-violet-100">
                <td className="py-2">{m.name}<br /><span className="text-sm">{m.email} | {m.phone}</span></td>
                <td>{m.docType || 'No document'}</td>
                <td className="capitalize">{m.status || 'pending'}</td>
                <td className="space-x-2">
                  {m.docId && <button className="underline" onClick={() => openDocument(m.docId)}>View document</button>}
                  {m.status !== 'approved' && <button className={button} onClick={() => decide(m.id, 'approved')}>Approve</button>}
                  {m.status !== 'rejected' && <button className="underline" onClick={() => decide(m.id, 'rejected')}>Reject</button>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>)}
      {view === 'analytics' && <Distribution students={students} />}
      {view === 'users' && (
      <section id="users" className={`${card} overflow-x-auto`}>
        <h2 className="text-xl font-bold">Students</h2>
        <table className="mt-3 w-full text-left">
          <thead><tr><th>Name</th><th>Email</th><th>Readiness</th></tr></thead>
          <tbody>
            {students.map((u) => (
              <tr key={u.id} className="border-t border-violet-100"><td className="py-2">{u.name}</td><td>{u.email}</td><td>{u.readiness.score}%</td></tr>
            ))}
          </tbody>
        </table>
      </section>)}
    </>
  )
}
