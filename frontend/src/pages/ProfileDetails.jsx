import {toPhoto} from '../services/photo'
import { useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import Field, { button } from '../components/Field.jsx'
import { request } from '../services/api.js'

const select = 'mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal'

export default function ProfileDetails({ user, onChange }) {
  const d = user.details || {}
  const [highest, setHighest] = useState(d.highest || '')
  const [photo, setPhoto] = useState('')
  const [message, setMessage] = useState('')
  const hasGrad = highest === 'Graduation' || highest === 'Post Graduation'

  async function pick(e) {
    const file = e.target.files[0]
    if (!file) return
    if (!/^image\/(jpeg|png)$/.test(file.type) || file.size > 5 * 1024 * 1024) {
      return setMessage('Choose a JPG or PNG image under 5 MB')
    }
    try {
      setPhoto(await toPhoto(file))
      setMessage('')
    } catch {
      setMessage('Could not read this image')
    }
  }

  async function save(e) {
    e.preventDefault()
    try {
      const data = Object.fromEntries(new FormData(e.target))
      onChange(await request('/profile/details', 'PUT', { ...data, highest, ...(photo && { photo }) }))
      setPhoto('')
      setMessage('Saved')
    } catch (err) {
      setMessage(err.message)
    }
  }

  const shown = photo || user.photo
  return (
    <form id="details" onSubmit={save} className={`${card} grid gap-8 lg:grid-cols-2`}>
      <section className="space-y-4">
        <h2 className="text-xl font-bold">My Profile</h2>
        <div className="flex items-center gap-4">
          {shown ? <img src={shown} alt="Profile" className="size-20 rounded-full object-cover" />
            : <span className="grid size-20 place-items-center rounded-full bg-violet-100 text-3xl">🎓</span>}
          <label className="text-sm font-bold">Profile Photo (JPG / PNG)
            <input type="file" accept=".jpg,.jpeg,.png" onChange={pick} className="block font-normal" />
          </label>
        </div>
        <Field label="Full Name" name="name" defaultValue={user.name} required />
        <Field label="Email" value={user.email} readOnly />
        <Field label="Mobile Number" name="phone" defaultValue={user.phone} pattern="[0-9]{10}" title="10 digit number" required />
        <Field label="College / University" name="college" defaultValue={d.college} required />
        <Field label="Course & Branch" name="course" defaultValue={d.course} placeholder="e.g. MCA" required />
        <label className="block text-sm font-bold">Current Semester
          <select name="semester" defaultValue={d.semester ?? ''} required className={select}>
            <option value="" disabled>Select semester</option>
            {Array.from({ length: 12 }, (_, i) => <option key={i + 1} value={i + 1}>{i + 1}</option>)}
          </select>
        </label>
      </section>
      <section className="space-y-4">
        <h2 className="text-xl font-bold">Academic Details</h2>
        <label className="block text-sm font-bold">Highest Education
          <select value={highest} onChange={(e) => setHighest(e.target.value)} required className={select}>
            <option value="" disabled>Select highest education</option>
            <option value="12th">12th / Intermediate</option>
            <option value="Graduation">Graduation</option>
            <option value="Post Graduation">Post Graduation</option>
          </select>
        </label>
        {highest && (
          <>
            {hasGrad && (
              <>
                <Field label="Graduation Course" name="gradCourse" defaultValue={d.gradCourse} placeholder="e.g. BCA, B.Sc" required />
                <Field label="Graduation Subject Combination" name="gradSubjects" defaultValue={d.gradSubjects} placeholder="e.g. Maths, Computer Science" required />
              </>
            )}
            <Field label="10th Percentage" name="tenthPercent" type="number" step="0.01" min="0" max="100" defaultValue={d.tenthPercent} required />
            <Field label="12th Percentage" name="twelfthPercent" type="number" step="0.01" min="0" max="100" defaultValue={d.twelfthPercent} required />
            <Field label="12th Subject Combination" name="twelfthSubjects" defaultValue={d.twelfthSubjects} placeholder="e.g. PCM" required />
            <Field label="Current Education" name="currentEducation" defaultValue={d.currentEducation} placeholder="e.g. MCA, 2nd year" required />
          </>
        )}
      </section>
      <div className="lg:col-span-2">
        <button className={button}>Save profile & academic details</button>
        <p aria-live="polite" className="mt-2">{message}</p>
      </div>
    </form>
  )
}
