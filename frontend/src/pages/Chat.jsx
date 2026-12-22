import { useEffect, useState, useRef } from 'react'
import { Send, Search, MessageCircle } from 'lucide-react'
import { request } from '../services/api'
import { Avatar } from './Classroom'

export function Inbox({ people, initial }) {
  const [id, pick] = useState(initial),
    [query, search] = useState('')
  const peer = people.find((p) => p.id === id)
  const matches = people.filter((p) =>
    p.name.toLowerCase().includes(query.toLowerCase()),
  )
  return (
    <div className="grid min-w-0 overflow-hidden rounded-2xl border border-slate-200 bg-white lg:grid-cols-[17rem_1fr]">
      <aside className={peer ? 'hidden p-3 lg:block' : 'p-3 lg:col-span-2'}>
        <h2 className="flex gap-2 p-2 text-xl font-bold text-teal-900">
          <MessageCircle /> Messages
        </h2>
        <label className="my-3 flex gap-2 rounded-xl bg-slate-100 p-3">
          <Search size={18} />
          <input
            className="w-full bg-transparent"
            placeholder="Search contacts"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
        </label>
        <div className="max-h-[55vh] overflow-auto">
          {matches.map((p) => (
            <button
              key={p.id}
              onClick={() => pick(p.id)}
              className={
                'flex w-full items-center gap-3 rounded-xl p-3 text-left ' +
                (peer?.id === p.id ? 'bg-teal-100' : 'hover:bg-slate-50')
              }
            >
              <Avatar person={p} />
              <b>{p.name}</b>
            </button>
          ))}
          {!matches.length &&
            (people.length ? 'No matches' : 'No connected contacts yet.')}
        </div>
      </aside>
      {peer && (
        <div className="min-w-0">
          <button
            className="p-3 font-bold text-teal-800"
            onClick={() => pick(null)}
          >
            ← All contacts
          </button>
          <Chat key={peer.id} person={peer} />
        </div>
      )}
    </div>
  )
}

export default function Chat({ person }) {
  const [messages, set] = useState([]),
    [error, warn] = useState(''),
    [busy, sending] = useState(false)
  const list = useRef(null)
  const path = '/messages/' + person.id
  useEffect(() => {
    let live = true
    async function refresh() {
      try {
        const data = await request(path)
        if (live) set((old) => (old.length > data.length ? old : data))
      } catch (e) {
        if (live) warn(e.message)
      }
    }
    refresh()
    const timer = setInterval(refresh, 5000)
    return () => {
      live = false
      clearInterval(timer)
    }
  }, [path])
  useEffect(() => {
    list.current.scrollTop = list.current.scrollHeight
  }, [messages.length])
  async function send(e) {
    e.preventDefault()
    const form = e.currentTarget
    sending(true)
    try {
      warn('')
      await request(path, 'POST', { text: form.elements.text.value })
      form.reset()
      set(await request(path))
    } catch (e) {
      warn(e.message)
    } finally {
      sending(false)
    }
  }
  return (
    <section className="min-w-0 overflow-hidden rounded-xl bg-[#efeae2]">
      <header className="flex items-center gap-3 bg-[#075e54] p-4 text-white">
        <Avatar person={person} />
        <div>
          <b>{person.name}</b>
          <small className="block text-teal-100">Direct chat</small>
        </div>
      </header>
      <ul
        ref={list}
        className="h-80 space-y-2 overflow-y-auto p-4 lg:h-96"
        style={{
          backgroundImage: 'radial-gradient(#dcd6cc 1px, transparent 1px)',
          backgroundSize: '18px 18px',
        }}
      >
        {!messages.length && (
          <li className="mx-auto w-fit rounded-lg bg-white p-2 text-sm">
            Say hello to {person.name}
          </li>
        )}
        {messages.map((m, i) => (
          <li
            key={i}
            className={
              'w-fit max-w-[85%] whitespace-pre-wrap break-words rounded-2xl px-4 py-2 text-slate-900 shadow-sm ' +
              (m.mine
                ? 'ml-auto rounded-tr-none bg-[#d9fdd3]'
                : 'rounded-tl-none bg-white')
            }
          >
            {m.text}
            <time className="ml-3 inline-block align-bottom text-[11px] text-slate-500">
              {new Date(m.at).toLocaleString(undefined, {
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
              })}
            </time>
          </li>
        ))}
      </ul>
      <form className="flex gap-2 bg-slate-100 p-3" onSubmit={send}>
        <input
          className="min-w-0 flex-1 rounded-full bg-white px-4"
          required
          name="text"
          maxLength={500}
          placeholder="Type a message"
          disabled={busy}
        />
        <button
          aria-label="Send"
          disabled={busy}
          className="rounded-full bg-teal-700 p-3 text-white"
        >
          <Send size={20} />
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
    </section>
  )
}
