import { useEffect, useState } from 'react'
import { Shell } from './components/Dashboard.jsx'
import StudentShell from './components/StudentShell.jsx'
import Admin from './pages/Admin.jsx'
import Auth from './pages/Auth.jsx'
import Landing from './pages/Landing.jsx'
import Home from './pages/Home.jsx'
import Mentor from './pages/Mentor.jsx'
import Pending from './pages/Pending.jsx'
import Student from './pages/Student.jsx'
import { request } from './services/api.js'

export default function App() {
  const [user, setUser] = useState(null)
  const [role, setRole] = useState(null)
  const [view, setView] = useState('top')

  useEffect(() => {
    if (localStorage.getItem('token')) {
      request('/me').then(setUser).catch((e) => e.status === 401 && localStorage.removeItem('token'))
    }
  }, [])

  useEffect(() => {
    window.scrollTo(0, 0)
    let current = true
    if (user) request('/me').then((fresh) => {
      if (current) setUser((previous) => previous === user ? fresh : previous)
    }).catch(() => {})
    return () => { current = false }
  }, [view]) // eslint-disable-line react-hooks/exhaustive-deps

  if (location.hash === '#status') return <Home />

  function logout() {
    localStorage.removeItem('token')
    setUser(null)
    setRole(null)
    setView('top')
  }

  if (!user && !role) return <Landing onStart={(r) => { setRole(r); window.scrollTo(0, 0) }} />

  if (!user) return <Auth onLogin={setUser} initialRole={role} onBack={() => setRole(null)} />

  if (user.role === 'student') return (
    <StudentShell user={user} view={view} onSelect={setView} onLogout={logout}>
      <Student user={user} onChange={setUser} view={view} go={setView} />
    </StudentShell>
  )

  const links = {
    mentor: [['top', 'Dashboard'], ['classrooms', 'Classrooms'], ['students', 'My Students'], ['communication', 'Messages & News'], ['notifications', 'Notifications'], ['mentor-profile', 'Mentor Profile']],
    admin: [['top', 'Admin Dashboard'], ['verification', 'Mentor Verification'], ['analytics', 'Analytics'], ['users', 'Students'], ['announce', 'Announcements']],
  }

  return (
    <Shell user={user} links={links[user.role]} active={view} onSelect={setView} onLogout={logout}>
      {user.role === 'admin' ? <Admin view={view} />
        : (user.status === 'approved' ? <Mentor user={user} onChange={setUser} view={view} /> : <Pending user={user} onChange={setUser} />)}
    </Shell>
  )
}
