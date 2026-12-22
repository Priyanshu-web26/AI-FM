import { toPhoto } from '../services/photo'
import { useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import Field, { button } from '../components/Field.jsx'
import { request } from '../services/api.js'

export default function MentorProfile({ user, onChange }) {
  const [message, setMessage] = useState('')
  const [uploading, setUploading] = useState(false)
  async function changePhoto(e) {
    const file = e.target.files[0]
    e.target.value = ''
    if (!file) return
    if (!['image/png', 'image/jpeg'].includes(file.type) || file.size > 5242880)
      return setMessage('Choose a JPG or PNG up to 5 MB.')
    setUploading(true)
    setMessage('Saving photo…')
    try {
      const photo = await toPhoto(file)
      onChange(await request('/mentor/photo', 'PUT', { photo }))
      setMessage('Photo saved')
    } catch (err) {
      setMessage(err.message || 'Could not read this image')
    } finally {
      setUploading(false)
    }
  }
  const p = user.mentorProfile || {}

  async function save(e) {
    e.preventDefault()
    try {
      onChange(
        await request(
          '/mentor/profile',
          'PUT',
          Object.fromEntries(new FormData(e.target)),
        ),
      )
      setMessage('Profile updated')
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <form
      id="mentor-profile"
      onSubmit={save}
      className={`${card} grid gap-4 sm:grid-cols-2`}
    >
      <h2 className="text-xl font-bold sm:col-span-2">Mentor Profile</h2>
      <div className="flex flex-wrap items-center gap-5 rounded-2xl bg-violet-50 p-5 sm:col-span-2">
        {user.photo ? (
          <img
            className="size-24 rounded-full object-cover ring-4 ring-white"
            alt="Mentor photo"
            src={user.photo}
          />
        ) : (
          <b className="text-3xl">{user.name[0]}</b>
        )}
        <label className="min-w-0 font-bold">
          Profile photo
          <input
            className="my-2 block w-full text-sm file:mr-2 file:rounded-lg file:bg-violet-700 file:p-2 file:text-white"
            disabled={uploading}
            type="file"
            accept="image/jpeg,image/png"
            onChange={changePhoto}
          />
          <small>JPG or PNG up to 5 MB · Saves immediately</small>
        </label>
      </div>
      <Field label="Full Name" name="name" defaultValue={user.name} required />
      <Field label="Email" value={user.email} readOnly />
      <Field
        label="Mobile Number"
        name="phone"
        defaultValue={user.phone}
        pattern="[0-9]{10}"
        title="10 digit number"
        required
      />
      <Field
        label="Qualification"
        name="qualification"
        defaultValue={p.qualification}
        required
      />
      <Field
        label="Subject Expertise"
        name="expertise"
        defaultValue={p.expertise}
        required
      />
      <Field
        label="Teaching Experience (years)"
        name="experience"
        type="number"
        min="0"
        max="60"
        step="0.5"
        defaultValue={p.experience}
        required
      />
      <p className="sm:col-span-2">
        Teacher ID verification: <b className="capitalize">{user.status}</b>
        {user.docType && ` (${user.docType})`}
      </p>
      <div className="sm:col-span-2">
        <button disabled={uploading} className={button}>
          Update profile
        </button>{' '}
        <span aria-live="polite">{message}</span>
      </div>
    </form>
  )
}
