import { useCallback, useEffect, useState } from 'react'
import { card } from '../components/Dashboard.jsx'
import { button } from '../components/Field.jsx'
import { Inbox } from './Chat'
import { Bio } from './Classroom'
import { request } from '../services/api.js'

export default function MentorSupport({ user, messages }) {
  const [mentors, setMentors] = useState([])
  const [error, warn] = useState('')
  const [chat, setChat] = useState(null)
  const load = useCallback(
    () =>
      request('/mentors')
        .then(setMentors)
        .catch((e) => warn(e.message)),
    [],
  )
  useEffect(() => {
    load()
  }, [load])
  const label = {
    pending: 'Request sent',
    accepted: 'Connected ✅',
    rejected: 'Request declined',
  }

  const connected = mentors.filter((m) => m.connection === 'accepted')
  if (messages)
    return (
      <>
        {error}
        <Inbox people={connected} />
      </>
    )
  return (
    <section className="space-y-5">
      <div className={card}>
        <h2 className="text-xl font-bold">Mentor Details</h2>
        <p className="my-2">
          Connect with an approved mentor to start a conversation.
        </p>
        {error || (!mentors.length && 'No approved mentors yet.')}
        <div className="grid gap-4 xl:grid-cols-2">
          {mentors.map((m) => (
            <article
              key={m.id}
              className="space-y-4 rounded-xl border border-violet-100 p-4"
            >
              <Bio person={m} />
              {m.connection === 'accepted' ? (
                <button className={button} onClick={() => setChat(m.id)}>
                  Message
                </button>
              ) : m.connection ? (
                <b>{label[m.connection]}</b>
              ) : (
                <button
                  className={button}
                  onClick={() =>
                    request('/mentors/' + m.id + '/connect', 'POST')
                      .then(load)
                      .catch((e) => warn(e.message))
                  }
                >
                  Connect
                </button>
              )}
            </article>
          ))}
        </div>
      </div>
      {chat && <Inbox key={chat} people={connected} initial={chat} />}
      <div className={card}>
        <h2 className="text-xl font-bold">Mentor Feedback & Suggestions</h2>
        {user.feedbackHistory.length === 0 && <p>No feedback yet.</p>}
        <ul className="mt-2 space-y-2">
          {[...user.feedbackHistory].reverse().map((f, i) => (
            <li key={i} className="rounded-lg bg-violet-50 p-3">
              {f.category && <b>[{f.category}] </b>}
              {f.text}
              <br />
              <small>
                {f.mentor} | {f.at.slice(0, 10)}
              </small>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
