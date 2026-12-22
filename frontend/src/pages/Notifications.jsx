import { useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import { request } from '../services/api.js'

export default function Notifications({ user }) {
  const [news, setNews] = useState([])
  useEffect(() => { request('/announcements').then(setNews).catch(() => {}) }, [])
  const pending = user.readiness.gaps.filter((g) => g.score == null).map((g) => g.skill)
  const latest = user.feedbackHistory[user.feedbackHistory.length - 1]

  return (
    <section id="notifications" className={`${card} grid gap-6 lg:grid-cols-3`}>
      <div><h2 className="font-bold">📢 Admin Announcements</h2>
        {news.length ? <ul>{news.map((n, i) => <li key={i}>{n.by ? `${n.by}: ` : ''}{n.text}</li>)}</ul> : <p>None.</p>}</div>
      <div><h2 className="font-bold">💬 Mentor Feedback</h2>
        <p>{latest ? `${latest.mentor}: ${latest.text}` : 'No feedback yet.'}</p></div>
      <div><h2 className="font-bold">📝 Upcoming Assessments</h2>
        {!user.careerGoal && !user.readiness.completed ? <p>Choose a career goal to see your quizzes.</p> : pending.length ? <ul>{pending.map((p) => <li key={p}>{p} is pending</li>)}</ul> : <p>All assessments taken.</p>}</div>
    </section>
  )
}
