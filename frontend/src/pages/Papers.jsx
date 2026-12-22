import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { FolderOpen, FileText, Clock, Maximize } from 'lucide-react'
import { request } from '../services/api'
import { button } from '../components/Field'

const field =
  'block w-full min-w-0 rounded-xl border border-slate-200 bg-white p-3 text-slate-900'
const box = 'rounded-2xl border border-slate-200 p-4 space-y-3'
const date = (t) => new Date(t * 1000).toLocaleString()
async function fileURL(path) {
  const res = await fetch('/api' + path, {
    headers: { Authorization: 'Bearer ' + localStorage.getItem('token') },
  })
  if (!res.ok) throw Error('File unavailable. Check access or refresh.')
  return URL.createObjectURL(await res.blob())
}

function Publisher({ path, paper = false, refresh }) {
  const [pdf, mode] = useState(true),
    [busy, set] = useState(false),
    [error, warn] = useState('')
  async function publish(e) {
    e.preventDefault()
    const form = e.currentTarget,
      data = new FormData(form)
    if (paper) {
      data.set(
        'start',
        Math.floor(
          (data.get('when')
            ? new Date(data.get('when')).getTime()
            : Date.now()) / 1000,
        ),
      )
      data.set(
        'minutes',
        Number(data.get('hours')) * 60 + Number(data.get('mins')),
      )
    }
    set(true)
    warn('')
    try {
      await request(path + (paper ? '/papers' : '/resources'), 'POST', data)
      form.reset()
      form.closest('details').open = false
      await refresh()
    } catch (e) {
      warn(e.message)
    } finally {
      set(false)
    }
  }
  return (
    <details className={box + ' bg-violet-50'}>
      <summary className="cursor-pointer font-bold text-violet-800">
        {paper ? '+ Create test' : '+ Add study material'}
      </summary>
      <form onSubmit={publish} className="space-y-3">
        {paper && (
          <select
            aria-label="Test type"
            className={field}
            value={pdf ? 'pdf' : 'short'}
            onChange={(e) => mode(e.target.value === 'pdf')}
          >
            <option value="pdf">PDF question paper · mentor graded</option>
            <option value="short">Short question · auto graded</option>
          </select>
        )}
        <input
          className={field}
          name="title"
          required
          maxLength={100}
          placeholder={paper ? 'Test title' : 'Material title'}
        />
        {(!paper || pdf) && (
          <label className="block">
            {paper
              ? 'Question paper · students see all pages'
              : 'PDF attachment'}{' '}
            · up to 5 MB
            <input
              className={field}
              type="file"
              accept="application/pdf,.pdf"
              name="pdf"
              required={paper}
            />
          </label>
        )}
        {paper ? (
          <>
            {!pdf && (
              <>
                <textarea
                  className={field}
                  required
                  name="question"
                  maxLength={500}
                  placeholder="Question"
                />
                <input
                  className={field}
                  name="answer"
                  required
                  maxLength={150}
                  placeholder="Correct answer"
                />
              </>
            )}
            <label className="block">
              Start time · local time (blank starts immediately)
              <input className={field} type="datetime-local" name="when" />
            </label>
            <div className="grid grid-cols-2 gap-3">
              <label>
                Duration · hours
                <input
                  className={field}
                  required
                  name="hours"
                  type="number"
                  defaultValue="1"
                  min="0"
                  max="24"
                />
              </label>
              <label>
                Minutes
                <input
                  className={field}
                  required
                  name="mins"
                  type="number"
                  defaultValue="0"
                  min="0"
                  max="59"
                />
              </label>
            </div>
            <p className="text-sm">
              Everyone finishes at the same time. Late starts get the remaining
              time. Maximum 24 hours.
            </p>
          </>
        ) : (
          <>
            <textarea
              className={field}
              name="notes"
              placeholder="Study notes"
              maxLength={3000}
            />
            <input
              className={field}
              type="url"
              name="url"
              placeholder="Study material link · https://…"
            />
            <input
              className={field}
              type="url"
              name="video"
              placeholder="YouTube video link"
            />
          </>
        )}
        <button className={button} disabled={busy}>
          {busy ? 'Uploading…' : paper ? 'Publish test' : 'Save material'}
        </button>
        {error && <p role="alert">{error}</p>}
      </form>
    </details>
  )
}
export function Resources({ path, items, teaching, load }) {
  const [error, warn] = useState('')
  async function download(m) {
    try {
      const a = document.createElement('a')
      a.href = await fileURL(path + '/resources/' + m.pdf)
      a.download = m.title + '.pdf'
      a.click()
      setTimeout(() => URL.revokeObjectURL(a.href), 30000)
    } catch (e) {
      warn(e.message)
    }
  }
  return (
    <>
      <h3 className="flex gap-2 font-bold">
        <FolderOpen /> Study material · {items.length}
      </h3>
      {teaching && <Publisher path={path} refresh={load} />}
      {error && <p role="alert">{error}</p>}
      {!items.length && <p>No materials yet.</p>}
      {[...items].reverse().map((m, i) => (
        <article key={i} className={box}>
          <b>{m.title}</b>
          <p className="whitespace-pre-wrap">{m.notes}</p>
          <div className="flex flex-wrap gap-4 font-semibold text-violet-700">
            {m.pdf && (
              <button onClick={() => download(m)}>Download PDF ↓</button>
            )}
            {m.url && (
              <a href={m.url} target="_blank" rel="noreferrer">
                Study link ↗
              </a>
            )}
            {m.video && (
              <a
                className="text-red-700"
                href={m.video}
                target="_blank"
                rel="noreferrer"
              >
                ▶ YouTube ↗
              </a>
            )}
          </div>
        </article>
      ))}
    </>
  )
}
function Viewer({ base, count }) {
  const [page, turn] = useState(0),
    [src, set] = useState(''),
    [error, warn] = useState('')
  useEffect(() => {
    let active = true,
      url
    set('')
    warn('')
    fileURL(base + '/page/' + page)
      .then((u) => {
        url = u
        if (active) set(u)
        else URL.revokeObjectURL(u)
      })
      .catch((e) => warn(e.message))
    return () => {
      active = false
      if (url) URL.revokeObjectURL(url)
    }
  }, [page, base])
  return (
    <div className="min-w-0">
      <div className="sticky top-0 flex justify-between bg-white p-3 font-semibold text-violet-800">
        <button disabled={!page} onClick={() => turn(page - 1)}>
          ← Prev
        </button>{' '}
        Page {page + 1} / {count}{' '}
        <button disabled={page + 1 >= count} onClick={() => turn(page + 1)}>
          Next →
        </button>
      </div>
      {src ? (
        <img
          className="w-full"
          src={src}
          alt={'Question paper page ' + (page + 1)}
        />
      ) : (
        error || 'Loading page…'
      )}
    </div>
  )
}
function Report({ t, base, refresh }) {
  const [error, warn] = useState('')
  async function grade(e, row) {
    e.preventDefault()
    try {
      await request(base + '/mark/' + row.id, 'PUT', {
        mark: Number(e.target.elements.score.value),
      })
      await refresh()
    } catch (e) {
      warn(e.message)
    }
  }
  return (
    <>
      <details>
        <summary className="cursor-pointer text-violet-700">
          View question paper
        </summary>
        {t.pages ? (
          <Preview base={base} count={t.pages} />
        ) : (
          <p>{t.question}</p>
        )}
      </details>
      <h4 className="font-semibold">
        Student activity · {t.rows.length} attempts
      </h4>
      <p className="text-xs text-slate-500">
        Updates every 5 seconds. A hidden tab can also mean the window was
        minimized. Counts are reported by the browser.
      </p>
      {t.rows.map((r) => (
        <div className="rounded-xl bg-slate-50 p-3" key={r.id}>
          <b>{r.name}</b> · {r.done ? 'Finished' : 'In progress'}
          <p className="text-sm font-semibold text-amber-800">
            Tab switches / hidden · {r.switches}　 Fullscreen exits · {r.exits}
          </p>
          {r.done && (
            <details>
              <summary className="cursor-pointer">
                View answer ·{' '}
                {r.mark == null
                  ? 'Awaiting grade'
                  : r.mark + '/' + (t.pages ? 100 : 1)}
              </summary>
              <p className="my-3 whitespace-pre-wrap break-words">
                {r.answer || 'No answer saved.'}
              </p>
              {t.pages > 0 && (
                <form className="flex gap-2" onSubmit={(e) => grade(e, r)}>
                  <input
                    className={field}
                    required
                    name="score"
                    type="number"
                    min="0"
                    max="100"
                    placeholder="Marks / 100"
                    defaultValue={r.mark ?? ''}
                  />
                  <button className={button}>Save marks</button>
                </form>
              )}
            </details>
          )}
        </div>
      ))}
      {error && <p role="alert">{error}</p>}
    </>
  )
}
function Preview(props) {
  const [show, set] = useState(false)
  return show ? (
    <Viewer {...props} />
  ) : (
    <button className="text-link" onClick={() => set(true)}>
      Load PDF
    </button>
  )
}
export function Papers({ path, teaching, load }) {
  const [items, set] = useState([]),
    [error, warn] = useState(''),
    [active, open] = useState(null),
    [now, tick] = useState(Date.now() / 1000)
  async function refresh() {
    try {
      const data = await request(path + '/papers')
      set(data.items)
      tick(data.now)
      warn('')
    } catch (e) {
      warn(e.message)
    }
  }
  useEffect(() => {
    if (active) return
    refresh()
    const timer = setInterval(refresh, 5000)
    return () => clearInterval(timer)
  }, [active, path])
  function close(message) {
    open(null)
    load()
    if (message) alert(message)
  }
  return (
    <>
      {teaching ? (
        <Publisher
          paper
          path={path}
          refresh={() => Promise.all([refresh(), load()])}
        />
      ) : (
        <p className="rounded-xl bg-amber-50 p-4 text-sm">
          Fullscreen required. Leaving fullscreen hides the paper. Your mentor
          sees counts of hidden tabs and fullscreen exits. The timer keeps
          running. Your last saved answer is submitted at closing time.
        </p>
      )}
      {error && <p role="alert">{error}</p>}
      {!items.length && <p>No tests yet.</p>}
      {items.map((t) => {
        const base = path + '/papers/' + t.id
        const early = now < t.start,
          late = t.start && now >= t.start + t.minutes * 60
        return (
          <article key={t.id} className={box}>
            <h3 className="flex items-center gap-2 text-lg font-bold">
              <FileText size={20} />
              {t.title}
            </h3>
            <p className="text-sm text-slate-600">
              {t.pages ? t.pages + ' page PDF' : 'Short answer'} ·{' '}
              {Math.floor(t.minutes / 60)} h {t.minutes % 60} min
            </p>
            <p className="flex items-center gap-2 text-sm">
              <Clock size={16} />
              {t.start
                ? date(t.start) + ' – ' + date(t.start + 60 * t.minutes)
                : 'Available now'}
            </p>
            {teaching ? (
              <Report
                t={t}
                base={base}
                refresh={() => {
                  load()
                  return refresh()
                }}
              />
            ) : t.done ? (
              <b>
                {t.mark == null
                  ? 'Submitted · awaiting marks'
                  : 'Score · ' + t.mark + '/' + (t.pages ? 100 : 1)}
              </b>
            ) : early ? (
              'Scheduled'
            ) : late ? (
              'Closed'
            ) : (
              <button className={button} onClick={() => open(t)}>
                {t.end ? 'Resume test' : 'Start test'}
              </button>
            )}
          </article>
        )
      })}
      {active &&
        createPortal(
          <Exam
            t={active}
            base={path + '/papers/' + active.id}
            close={close}
          />,
          document.body,
        )}
    </>
  )
}

function Exam({ t, base, close }) {
  const panel = useRef(null),
    running = useRef(false),
    pending = useRef(false),
    last = useRef(''),
    draft = useRef('')
  const [full, screen] = useState(false),
    [session, set] = useState(null),
    [busy, wait] = useState(false)
  const [left, tick] = useState(0),
    [error, warn] = useState(''),
    [status, note] = useState(''),
    [value, write] = useState('')
  function leave(message) {
    running.current = false
    if (document.fullscreenElement === panel.current)
      document.exitFullscreen().catch(() => {})
    close(message)
  }
  async function start() {
    wait(true)
    warn('')
    try {
      await panel.current.requestFullscreen()
      if (!session) {
        const data = await request(base + '/start', 'POST')
        data.until = performance.now() + 1000 * (data.end - data.now)
        draft.current = last.current = data.answer
        write(data.answer)
        tick(Math.ceil(data.end - data.now))
        set(data)
        running.current = true
      }
    } catch (e) {
      warn(e.message || 'Fullscreen unavailable. Try a desktop browser.')
    } finally {
      wait(false)
    }
  }
  function save() {
    if (!running.current || pending.current || last.current === draft.current)
      return
    const answer = draft.current
    pending.current = true
    request(base + '/save', 'POST', { answer })
      .then(() => {
        last.current = answer
        if (draft.current === answer) note('Saved')
      })
      .catch(() => note('Save failed · retrying…'))
      .finally(() => {
        pending.current = false
      })
  }
  useEffect(() => {
    const el = panel.current
    const root = document.getElementById("root")
    root.inert = true
    function log(kind) {
      if (!running.current) return
      fetch('/api' + base + '/' + kind, {
        method: 'POST',
        keepalive: true,
        headers: { Authorization: 'Bearer ' + localStorage.getItem('token') },
      })
        .then((r) => {
          if (!r.ok) throw Error()
        })
        .catch(() => warn('Activity sync failed. Check your connection.'))
      save()
    }
    function change() {
      const on = document.fullscreenElement === el
      screen(on)
      if (!on) log('exit')
    }
    function visibility() {
      if (document.hidden) log('hidden')
    }
    document.addEventListener('fullscreenchange', change)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      document.removeEventListener('fullscreenchange', change)
      document.removeEventListener('visibilitychange', visibility)
      root.inert = false
    }
  }, [])
  useEffect(() => {
    if (!session) return
    const timer = setInterval(() => {
      const seconds = Math.ceil((session.until - performance.now()) / 1000)
      tick(Math.max(seconds, 0))
      if (seconds <= 0 && running.current)
        leave('Time ended. The last saved answer is final.')
      else save()
    }, 500)
    return () => clearInterval(timer)
  }, [session])
  async function finish() {
    if (!window.confirm('Submit this answer and end the test?')) return
    wait(true)
    try {
      await request(base + '/finish', 'POST', { answer: value })
      leave()
    } catch (e) {
      warn(e.message)
      wait(false)
    }
  }
  return (
    <div role="dialog" aria-modal="true"
      ref={panel}
      className="fixed inset-0 z-[9999] m-0 h-dvh max-h-none w-screen max-w-none overflow-auto bg-slate-50 text-slate-900"
    >
      <header className="sticky top-0 z-10 flex items-center justify-between gap-4 bg-indigo-950 p-4 text-white">
        <b>{t.title}</b>
        {session && (
          <strong className="font-mono text-xl">
            {[Math.floor(left / 3600), Math.floor(left / 60) % 60, left % 60]
              .map((n) => String(n).padStart(2, '0'))
              .join(':')}
          </strong>
        )}
      </header>
      {error && (
        <p className="p-4 text-red-700" role="alert">
          {error}
        </p>
      )}
      {full && session ? (
        <div className="mx-auto grid max-w-7xl gap-5 p-5 lg:grid-cols-[3fr_2fr]">
          <section className="max-h-[48vh] overflow-auto rounded-xl bg-white lg:max-h-[80vh]">
            {t.pages ? (
              <Viewer base={base} count={t.pages} />
            ) : (
              <h2 className="p-6 text-xl font-semibold">{session.question}</h2>
            )}
          </section>
          <section className={box + ' bg-white'}>
            <label className="font-bold" htmlFor="sheet">
              Answer sheet
            </label>
            <textarea
              id="sheet"
              value={value}
              disabled={busy}
              onChange={(e) => {
                draft.current = e.target.value
                write(e.target.value)
                note('Saving…')
              }}
              maxLength={30000}
              className={field + ' h-52 lg:h-[48vh]'}
              placeholder={
                t.pages ? 'Number each answer to match the PDF.' : 'Your answer'
              }
            />
            <div role="status">{status}</div>
            <button className={button} disabled={busy} onClick={finish}>
              Submit test
            </button>
          </section>
        </div>
      ) : (
        <div className="mx-auto mt-16 max-w-lg space-y-5 rounded-2xl bg-white p-8 shadow">
          <Maximize />
          <h2 className="text-xl font-bold">
            {session ? 'Return to fullscreen' : 'Fullscreen test'}
          </h2>
          <p>
            Tab hiding and fullscreen exits are counted and shared with your
            mentor. Leaving fullscreen hides the questions. The timer continues.
          </p>
          <button disabled={busy} className={button} onClick={start}>
            {busy
              ? 'Opening…'
              : session
                ? 'Resume fullscreen'
                : 'Enter fullscreen'}
          </button>
          <button
            disabled={busy}
            className="ml-4 underline"
            onClick={() => leave()}
          >
            {session ? 'Leave test · timer continues' : 'Cancel'}
          </button>
        </div>
      )}
    </div>
  )
}
