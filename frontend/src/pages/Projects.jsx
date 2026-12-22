import { useCallback, useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import Field, { button } from '../components/Field.jsx'
import { openFile, request } from '../services/api.js'

export default function Projects({ onChange }) {
  const [items, setItems] = useState({ projects: [], certificates: [] })
  const [message, setMessage] = useState('')
  const load = useCallback(async () => {
    setItems(await request('/portfolio'))
    onChange(await request('/me'))
  }, [onChange])
  useEffect(() => { load().catch(() => {}) }, []) // eslint-disable-line react-hooks/exhaustive-deps

  async function send(e, path, asJson) {
    e.preventDefault()
    const form = e.target
    const data = new FormData(form)
    try {
      if (!asJson && data.get('document').size > 5 * 1024 * 1024) return setMessage('File must be 5 MB or smaller')
      await request(path, 'POST', asJson ? Object.fromEntries(data) : data)
      form.reset()
      setMessage('Saved')
      await load()
    } catch (err) { setMessage(err.message) }
  }

  const remove = (kind, id) => request(`/portfolio/${kind}/${id}`, 'DELETE').then(load).catch((e) => setMessage(e.message))

  return (
    <section id="portfolio" className={`${card} grid gap-8 lg:grid-cols-2`}>
      <div className="space-y-3">
        <h2 className="text-xl font-bold">Projects</h2>
        <form onSubmit={(e) => send(e, '/projects', true)} className="space-y-3">
          <Field label="Project Title" name="title" required />
          <label className="block text-sm font-bold">Project Description
            <textarea name="description" required maxLength={500} className="mt-1 w-full rounded-lg border border-slate-300 p-2 font-normal" />
          </label>
          <Field label="Technology Used" name="tech" placeholder="e.g. React, Flask" required />
          <Field label="GitHub Repository Link" name="github" type="url" placeholder="https://github.com/..." required />
          <button className={button}>Add project</button>
        </form>
        <ul className="space-y-2">
          {items.projects.map((p) => (
            <li key={p.id} className="rounded-lg bg-violet-50 p-3">
              <b>{p.title}</b> ({p.tech})<p>{p.description}</p>
              <a href={p.github} target="_blank" rel="noreferrer" className="underline">Repository</a>
              <button className="ml-4 underline" onClick={() => remove('projects', p.id)}>Delete</button>
            </li>
          ))}
        </ul>
      </div>
      <div className="space-y-3">
        <h2 className="text-xl font-bold">Certificates</h2>
        <form onSubmit={(e) => send(e, '/certificates', false)} className="space-y-3">
          <Field label="Certificate Name" name="name" required />
          <label className="block text-sm font-bold">Upload Certificate (PDF / JPG / PNG, max 5 MB)
            <input type="file" name="document" accept=".pdf,.jpg,.jpeg,.png" required className="block font-normal" />
          </label>
          <button className={button}>Upload certificate</button>
        </form>
        <ul className="space-y-2">
          {items.certificates.map((c) => (
            <li key={c.id} className="rounded-lg bg-violet-50 p-3">{c.name}
              <button className="ml-4 underline" onClick={() => openFile(`/certificates/${c.id}/file`).catch((e) => setMessage(e.message))}>View</button>
              <button className="ml-4 underline" onClick={() => remove('certificates', c.id)}>Delete</button>
            </li>
          ))}
        </ul>
      </div>
      <p aria-live="polite" className="lg:col-span-2">{message}</p>
    </section>
  )
}
