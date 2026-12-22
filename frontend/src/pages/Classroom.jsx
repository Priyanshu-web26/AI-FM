import { Papers, Resources } from './Papers'
import { useEffect, useState } from 'react'
import { BookOpen, ChevronRight } from 'lucide-react'
import { card } from '../components/Dashboard'
import { button } from '../components/Field'
import { request } from '../services/api'

const field =
  'min-w-0 w-full rounded-xl border border-slate-200 bg-white p-3 text-slate-900'
export function Avatar({ person }) {
  const style =
    'size-11 shrink-0 rounded-full object-cover bg-violet-100 text-violet-800 grid place-items-center font-bold'
  return person.photo ? (
    <img className={style} src={person.photo} alt={person.name} />
  ) : (
    <span className={style}>{person.name[0]}</span>
  )
}
export function Bio({ person: m }) {
  return (
    <div className="flex items-center gap-3 break-words">
      <Avatar person={m} />
      <div className="min-w-0">
        <b>{m.name}</b>
        <p className="text-sm text-violet-700">
          {[
            m.expertise,
            m.qualification,
            m.experience != null && m.experience + ' years',
          ]
            .filter(Boolean)
            .join(' · ')}
        </p>
        <small>{m.email}</small>
      </div>
    </div>
  )
}

export default function Classroom({ teaching = false }) {
  const [rooms, setRooms] = useState([]),
    [active, open] = useState(null),
    [error, warn] = useState('')
  const path = teaching ? '/classrooms' : '/my-classrooms'
  async function load(id) {
    try {
      const list = await request(path)
      setRooms(list)
      if (id) open(list.find((r) => r.id === id))
    } catch (e) {
      warn(e.message)
    }
  }
  useEffect(() => {
    load()
  }, [])
  async function enter(e) {
    e.preventDefault()
    try {
      warn('')
      const room = await request(
        teaching ? path : '/classrooms/join',
        'POST',
        Object.fromEntries(new FormData(e.currentTarget)),
      )
      await load(room.id)
    } catch (e) {
      warn(e.message)
    }
  }
  if (active)
    return <Room room={active} teaching={teaching} back={() => open(null)} />
  return (
    <section className={card}>
      <h2 className="text-xl font-bold">
        {teaching ? 'Create classroom' : 'Join with the code'}
      </h2>
      <form className="my-4 flex gap-2" onSubmit={enter}>
        <input
          className={field}
          required
          name={teaching ? 'name' : 'code'}
          maxLength={teaching ? 60 : 6}
          placeholder={
            teaching ? 'Classroom name' : '6-character classroom code'
          }
        />
        <button className={button}>{teaching ? 'Create' : 'Join'}</button>
      </form>
      <p role="alert">{error}</p>
      <h2 className="mt-8 font-bold">My classrooms</h2>
      {!rooms.length && (
        <p className="py-4 text-slate-500">Your classrooms will appear here.</p>
      )}
      <div className="mt-3 grid gap-4 md:grid-cols-2">
        {rooms.map((r) => (
          <button
            key={r.id}
            onClick={() => open(r)}
            className="flex items-center gap-4 rounded-2xl bg-gradient-to-br from-indigo-950 to-violet-700 p-6 text-left text-white hover:shadow-lg"
          >
            <BookOpen />
            <span className="min-w-0 flex-1 break-words">
              <strong className="block text-xl">{r.name}</strong>
              {r.mentor || 'Code · ' + r.code}
            </span>
            <ChevronRight />
          </button>
        ))}
      </div>
    </section>
  )
}

function Room({ room, teaching, back }) {
  const [data, set] = useState(null),
    [tab, select] = useState('Study material'),
    [error, warn] = useState('')
  const path = '/classrooms/' + room.id
  const load = () =>
    request(path)
      .then(set)
      .catch((e) => warn(e.message))
  useEffect(() => {
    load()
  }, [])
  const tests = tab === 'Tests'
  return (
    <section className={card + ' space-y-5 break-words'}>
      <button className="text-violet-700" onClick={back}>
        ← My classrooms
      </button>
      <header className="rounded-2xl bg-gradient-to-r from-indigo-950 to-violet-700 p-6 text-white">
        <h2 className="text-3xl font-bold">{room.name}</h2>
        {data && (
          <p className="mt-2">
            {data.members.length} students · {data.tests.length} tests{' '}
            {teaching && ' · Join code ' + room.code}
          </p>
        )}
      </header>
      {data && (
        <>
          <div>
            <small className="uppercase tracking-widest">Class mentor</small>
            <Bio person={data.mentor} />
          </div>
          <nav className="flex flex-wrap gap-2">
            {['Study material', 'Tests', 'Ranking'].map((t) => (
              <button
                className={
                  tab === t ? button : 'rounded-xl bg-slate-100 px-4 py-2'
                }
                key={t}
                onClick={() => {
                  select(t)
                  warn('')
                }}
              >
                {t === 'Study material' ? '📁 Study material' : t}
              </button>
            ))}
          </nav>
          {tab === 'Study material' && (
            <Resources
              path={path}
              items={data.materials}
              teaching={teaching}
              load={load}
            />
          )}
          {tests && <Papers path={path} teaching={teaching} load={load} />}
          {tab === 'Ranking' && (
            <>
              <p>
                Total marks · PDF tests out of 100, short questions out of 1.
                Equal scores share a rank.
              </p>
              {!data.members.length && 'No students yet.'}
              {data.members.map((m, i) => (
                <div
                  key={i}
                  className="flex items-center gap-3 rounded-xl bg-violet-50 p-3"
                >
                  <b>
                    #{1 + data.members.findIndex((x) => x.points === m.points)}
                  </b>
                  <Avatar person={m} />
                  <span className="flex-1">
                    {m.name}
                    {m.me ? ' (you)' : ''}
                  </span>
                  <b>{m.points} pts</b>
                </div>
              ))}
            </>
          )}
        </>
      )}
      <p role="alert">{error}</p>
    </section>
  )
}
