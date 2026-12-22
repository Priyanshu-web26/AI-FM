import { useEffect, useRef, useState } from 'react'
import { Mic, Volume2, Square, RotateCcw } from 'lucide-react'
import { request } from '../services/api'

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
const speaker = window.speechSynthesis
const supported = Recognition && speaker && window.SpeechSynthesisUtterance

export default function Interview({ goal }) {
  const [audio, auto] = useState(Boolean(supported))
  const [data, setData] = useState(null)
  const [answer, write] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, warn] = useState('')
  const [voiceError, notify] = useState('')
  const [language, choose] = useState('en-IN')
  const [speaking, say] = useState(false)
  const [listening, listen] = useState(false)
  const mic = useRef(null),
    playback = useRef(0),
    alive = useRef(true)
  const path = '/interview?goal=' + encodeURIComponent(goal)
  const session = data?.session
  const turns = session?.turns || []
  const done = session && !session.question
  const latest = turns.at(-1)

  function silence() {
    playback.current++
    speaker?.cancel()
    say(false)
  }
  function play(...parts) {
    if (!supported || mic.current) return
    silence()
    notify('')
    const id = playback.current
    const queue = parts
      .filter(Boolean)
      .flatMap((part) => part.match(/[^.!?।]+[.!?।]*/g) || [part])
    function next() {
      if (id !== playback.current) return
      if (!queue.length) {
        say(false)
        return
      }
      const line = new SpeechSynthesisUtterance(queue.shift())
      line.lang = /[ऀ-ॿ]/.test(line.text) ? 'hi-IN' : 'en-IN'
      line.rate = 0.95
      line.onend = next
      line.onerror = () => {
        if (id === playback.current) {
          say(false)
          notify(
            'Audio unavailable. Check your device voices and press Replay.',
          )
        }
      }
      say(true)
      speaker.speak(line)
    }
    next()
  }
  function record() {
    silence()
    notify('')
    const input = new Recognition()
    input.lang = language
    input.continuous = true
    input.interimResults = true
    mic.current = input
    let heard = '',
      failed = false
    input.onresult = (e) => {
      if (mic.current !== input) return
      heard = Array.from(e.results, (r) => r[0].transcript)
        .join(' ')
        .trim()
      write(heard)
    }
    input.onerror = (e) => {
      if (mic.current !== input) return
      failed = true
      notify(
        {
          'not-allowed':
            'Allow microphone access in your browser and try again.',
          network:
            'Speech recognition needs an internet connection. Try again.',
          'no-speech': 'No speech detected. Try again.',
        }[e.error] ||
          'Check your microphone and speech language, then try again.',
      )
    }
    input.onend = () => {
      if (mic.current !== input) return
      mic.current = null
      listen(false)
      if (!heard && !failed) notify('No speech detected. Try again.')
    }
    try {
      input.start()
      listen(true)
    } catch {
      mic.current = null
      notify('Microphone unavailable. Check permissions and retry.')
    }
  }
  async function run(method) {
    silence()
    setBusy(true)
    warn('')
    notify('')
    try {
      const result = await request(
        path,
        method,
        method === 'POST' ? { answer, version: session.version } : undefined,
      )
      if (!alive.current) return
      setData(result)
      write('')
      if (audio && method !== 'GET')
        play(
          result.session.turns.at(-1)?.feedback,
          result.session.question || 'Interview complete.',
        )
    } catch (e) {
      warn(e.message)
    } finally {
      if (alive.current) setBusy(false)
    }
  }
  useEffect(() => {
    alive.current = true
    run('GET')
    return () => {
      alive.current = false
      playback.current++
      speaker?.cancel()
      const input = mic.current
      mic.current = null
      input?.abort()
    }
  }, [goal])
  return (
    <section className="space-y-4">
      <header className="rounded-3xl bg-gradient-to-br from-indigo-950 to-violet-700 p-6 text-white">
        <div className="flex items-center gap-2">
          <Volume2 /> AI Interview
        </div>
        <h2 className="my-3 text-3xl font-bold">{goal}</h2>
        {data && (
          <p>
            {done
              ? 'Interview complete'
              : session
                ? 'Question ' + (turns.length + 1) + ' of ' + data.total
                : '4 foundation questions + 6 advanced scenarios'}
          </p>
        )}
        {session && (
          <progress
            className="mt-4 h-2 w-full accent-teal-300"
            value={turns.length}
            max={data.total}
          />
        )}
      </header>
      {session?.question && (
        <article className="panel space-y-3">
          <b className="text-violet-700">Interview question</b>
          <p className="text-sm font-semibold text-indigo-700">
            {turns.length >= 4
              ? 'Hard round · ' + (turns.length - 3) + ' of 6'
              : 'Foundation · ' + (turns.length + 1) + ' of 4'}{' '}
            ·{' '}
            {session.source === 'gemini'
              ? 'Gemini'
              : session.source === 'guide' || !session.source
                ? 'Practice bank'
                : 'AI'}
          </p>
          <p className="text-xl font-semibold">{session.question}</p>
        </article>
      )}
      {latest && (
        <div className="rounded-xl bg-teal-50 p-4 text-teal-950">
          {latest.feedback}
        </div>
      )}
      {supported && (
        <label className="flex gap-2">
          <input
            type="checkbox"
            checked={audio}
            onChange={(e) => {
              auto(e.target.checked)
              if (!e.target.checked) silence()
            }}
          />
          Read questions and feedback aloud
        </label>
      )}
      {!supported ? (
        <div className="panel space-y-4">
          <p>
            Voice unavailable here. Use Chrome for microphone and speaker
            support.
          </p>
          {data &&
            (session?.question ? (
              <>
                <textarea
                  className="w-full rounded-xl border p-3"
                  placeholder="Your answer"
                  value={answer}
                  maxLength={1500}
                  onChange={(e) => write(e.target.value)}
                />
                <button
                  className="primary"
                  disabled={busy || !answer.trim()}
                  onClick={() => run('POST')}
                >
                  Submit answer
                </button>
              </>
            ) : (
              <button
                className="primary"
                disabled={busy}
                onClick={() => run('PUT')}
              >
                {done ? 'Start again' : 'Start interview'}
              </button>
            ))}
        </div>
      ) : (
        data && (
          <div className="panel space-y-5 text-center">
            <div
              className={
                'mx-auto grid size-20 place-items-center rounded-full ' +
                (listening
                  ? 'animate-pulse bg-rose-100 text-rose-700'
                  : speaking
                    ? 'animate-pulse bg-teal-100 text-teal-800'
                    : 'bg-violet-100 text-violet-700')
              }
            >
              {listening ? <Mic size={36} /> : <Volume2 size={36} />}
            </div>
            <h3 role="status" className="text-xl font-bold">
              {busy
                ? 'Please wait…'
                : listening
                  ? 'Listening…'
                  : speaking
                    ? 'Interviewer speaking…'
                    : answer
                      ? 'Answer recorded'
                      : done
                        ? 'Review your interview'
                        : session
                          ? 'Listen and answer'
                          : 'Ready for voice practice?'}
            </h3>
            {!done && (
              <label className="block">
                Answer language{' '}
                <select
                  className="rounded-xl border p-2"
                  value={language}
                  disabled={listening || busy}
                  onChange={(e) => choose(e.target.value)}
                >
                  <option value="en-IN">English (India)</option>
                  <option value="hi-IN">हिन्दी</option>
                </select>
              </label>
            )}
            <div className="flex flex-wrap items-center justify-center gap-3">
              {speaking ? (
                <button className="primary" onClick={silence}>
                  <Square size={16} /> Stop audio
                </button>
              ) : (
                !listening &&
                !busy && (
                  <>
                    {session?.question && (
                      <button
                        className="text-link"
                        onClick={() => play(session.question)}
                      >
                        <Volume2 size={18} /> Replay question
                      </button>
                    )}
                    {latest && (
                      <button
                        className="text-link"
                        onClick={() => play(latest.feedback)}
                      >
                        Replay feedback
                      </button>
                    )}
                    {!session || done ? (
                      <button className="primary" onClick={() => run('PUT')}>
                        {done ? 'Start again' : 'Start interview'}
                      </button>
                    ) : (
                      <>
                        <button className="primary" onClick={record}>
                          <Mic size={18} />
                          {answer ? 'Record again' : 'Speak answer'}
                        </button>
                        {answer && (
                          <button
                            className="primary"
                            disabled={answer.length > 1500}
                            onClick={() => run('POST')}
                          >
                            {turns.length === data.total - 1
                              ? 'Finish interview'
                              : 'Submit answer'}
                          </button>
                        )}
                      </>
                    )}
                  </>
                )
              )}
              {listening && (
                <button
                  className="primary !bg-rose-600"
                  onClick={() => mic.current?.stop()}
                >
                  <Square size={16} /> Stop recording
                </button>
              )}
            </div>
            {answer.length > 1500 && (
              <p>Answer too long. Record a shorter response.</p>
            )}
            {voiceError && (
              <p role="alert" className="text-rose-700">
                {voiceError}
              </p>
            )}
            {answer && (
              <details>
                <summary className="cursor-pointer">
                  Check voice transcript
                </summary>
                <p className="break-words">{answer}</p>
              </details>
            )}
            {latest?.mode === 'guide' && (
              <p>Guided practice tip · AI unavailable</p>
            )}
            {done && (
              <p>
                Your completed interview will remain available when you start
                again.
              </p>
            )}
            <p className="text-sm text-slate-500">
              {data.provider === 'guide'
                ? 'Practice bank · Questions may repeat without Gemini.'
                : data.provider === 'qwen'
                  ? 'Local AI feedback.'
                  : 'Your transcript and interview context go to ' +
                    data.provider +
                    ' for feedback and new questions.'}{' '}
              Your browser may process speech online. StudentPulse saves
              submitted transcripts, not audio.
            </p>
          </div>
        )
      )}
      {error && (
        <p role="alert">
          {error} <button onClick={() => run('GET')}>Reload interview</button>
        </p>
      )}
      {[done && session, session?.last].map(
        (record, n) =>
          record && (
            <details key={n} className="panel space-y-4">
              <summary className="cursor-pointer font-bold text-violet-800">
                {n ? 'Last interview' : 'Completed interview'} ·{' '}
                {record.turns.length} answers{' '}
                {record.completed &&
                  ' · ' + new Date(record.completed).toLocaleString()}
              </summary>
              <p className="text-sm">
                {goal} · {record.turns.length} questions
              </p>
              {record.turns.map((t, i) => (
                <article
                  key={i}
                  className="space-y-2 break-words border-t border-slate-200 pt-4"
                >
                  <p className="text-xs font-semibold uppercase tracking-wide text-violet-700">
                    {i < 4 ? 'Foundation' : 'Hard round'} · {i + 1}
                  </p>
                  <h4 className="font-bold">{t.question}</h4>
                  <p className="whitespace-pre-wrap">
                    <b>Your answer</b> · {t.answer}
                  </p>
                  <p className="rounded-xl bg-teal-50 p-3 text-teal-950">
                    <b>{t.mode === 'guide' ? 'Practice tip' : 'Feedback'}</b> ·{' '}
                    {t.feedback}
                  </p>
                  {supported && (
                    <button
                      className="text-link"
                      disabled={busy || listening}
                      onClick={() => play(t.question, t.answer, t.feedback)}
                    >
                      <RotateCcw size={15} /> Listen to round {i + 1}
                    </button>
                  )}
                </article>
              ))}
            </details>
          ),
      )}
    </section>
  )
}
