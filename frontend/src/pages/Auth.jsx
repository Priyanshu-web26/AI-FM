import { useState } from 'react'
import art from '../assets/auth.jpg'
import { request } from '../services/api.js'

const input = 'w-full rounded-xl border border-violet-200 bg-white px-4 py-3'
const docs = ['Teacher ID Card', 'Teaching Experience Certificate', 'Appointment Letter', 'UGC NET Certificate', 'Other Teaching Certificate']
const tiles = ['📈 Track Progress', '🎯 Assess Skills', '💡 Get Guidance', '🗂️ Manage Projects', '📅 Plan Learning', '👥 Connect & Grow']

export default function Auth({ onLogin, initialRole, onBack }) {
  const [isNew, setNew] = useState(false)
  const [role, setRole] = useState(initialRole)
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    setError('')
    const form = new FormData(e.target)
    const data = Object.fromEntries(form)
    const withFile = isNew && role === 'mentor'
    if (isNew && data.password !== data.confirm) return setError('Passwords do not match')
    if (withFile && data.document.size > 5 * 1024 * 1024) return setError('File must be 5 MB or smaller')
    form.set('role', role)
    try {
      const res = await request(isNew ? '/register' : '/login', 'POST', withFile ? form : { ...data, role })
      localStorage.setItem('token', res.token)
      onLogin(res.user)
    } catch (err) {
      setError(err.message)
    }
  }
  const field = (name, placeholder, type = 'text', extra = {}) => (
    <input className={input} name={name} type={type} placeholder={placeholder} aria-label={placeholder} required {...extra} />
  )

  return (
    <main className="grid min-h-screen lg:grid-cols-2 bg-linear-to-br from-[#160f45] to-[#4c1d95]">
      <section className="hidden flex-col p-12 text-white lg:flex">
        <button onClick={onBack} className="self-start text-2xl font-bold">🎓 StudentPulse <span className="text-violet-400">AI</span></button>
        <h1 className="mt-10 text-4xl font-bold">AI-Powered Platform for Student <span className="text-violet-400">Success</span></h1>
        <p className="mt-4">Track your learning, build skills, get personalized guidance and be career ready.</p>
        <ul className="mt-6 grid grid-cols-3 gap-3 text-sm">{tiles.map((t) => <li key={t} className="rounded-xl bg-white/10 p-4 text-center">{t}</li>)}</ul>
        <img src={art} alt="" className="mt-auto rounded-3xl [mask-image:radial-gradient(closest-side,black_80%,transparent)]" />
      </section>
      <section className="flex items-center justify-center bg-violet-50 p-6 lg:rounded-l-[4rem]">
        <form onSubmit={submit} className="w-full max-w-md space-y-4 rounded-3xl bg-white p-8 shadow-xl">
          <h2 className="text-center text-3xl font-bold">{role === 'admin' ? 'Admin Login' : isNew ? 'Create Your Account' : 'Welcome Back 👋'}</h2>
          {isNew && (
            <>
              <div className="grid grid-cols-2 gap-3">
                {['student', 'mentor'].map((r) => (
                  <button key={r} type="button" aria-pressed={role === r} onClick={() => setRole(r)}
                    className={`rounded-xl border-2 py-4 font-bold capitalize ${role === r ? 'border-violet-600 bg-violet-50' : 'border-violet-100'}`}>
                    {r === 'student' ? '🎓' : '👥'} {r}
                  </button>
                ))}
              </div>
              {field('name', 'Full Name')}
              {field('phone', 'Mobile Number', 'tel', { pattern: '[0-9]{10}', title: '10 digit number' })}
            </>
          )}
          {field('email', 'Email Address', 'email')}
          {field('password', 'Password', show ? 'text' : 'password', { minLength: 8 })}
          {isNew && field('confirm', 'Confirm Password', show ? 'text' : 'password')}
          {isNew && role === 'mentor' && (
            <>
              <select name="docType" required defaultValue="" aria-label="Verification document" className={input}>
                <option value="" disabled>Select Verification Document</option>
                {docs.map((d) => <option key={d}>{d}</option>)}
              </select>
              <label className="block text-sm font-bold">Upload Document (PDF / JPG / PNG, max 5 MB)
                <input type="file" name="document" accept=".pdf,.jpg,.jpeg,.png" required className="mt-1 block w-full font-normal" />
              </label>
              <p className="text-sm text-slate-600">Your account becomes active after admin verification.</p>
            </>
          )}
          <label className="flex gap-2 text-sm"><input type="checkbox" onChange={(e) => setShow(e.target.checked)} /> Show password</label>
          {error && <p role="alert" className="text-alert">{error}</p>}
          <button className="w-full rounded-xl bg-violet-700 py-3 font-bold text-white">{isNew ? 'Create Account' : 'Sign In'} →</button>
          {role !== 'admin' && <button type="button" onClick={() => { setNew(!isNew); setError('') }} className="w-full font-bold text-violet-700">
            {isNew ? 'Already have an account? Sign In' : "Don't have an account? Create Account"}
          </button>}
          <button type="button" onClick={onBack} className="w-full text-sm underline">Back to home</button>
        </form>
      </section>
    </main>
  )
}
