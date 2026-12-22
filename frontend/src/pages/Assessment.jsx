import { useEffect, useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  BookOpenCheck,
  CheckCircle2,
  CircleDashed,
  RotateCcw,
  Sparkles,
  X,
} from 'lucide-react'
import { request } from '../services/api.js'
import { SkillBar } from './CareerAnalysis.jsx'

export default function Assessment({ user, onChange, go, ask }) {
  const [quiz, setQuiz] = useState(null)
  const [index, setIndex] = useState(0)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [result, setResult] = useState(null)
  const r = user.readiness

  async function start(gap) {
    setBusy(true)
    setError('')
    try {
      const { questions, token, source } = await request(
        `/assessment/${gap.id}/start`,
        'POST',
      )
      setQuiz({
        gap,
        token,
        source,
        questions,
        answers: questions.map(() => null),
      })
      setIndex(0)
      setResult(null)
      window.scrollTo(0, 0)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  async function submit() {
    setBusy(true)
    setError('')
    try {
      const updated = await request(`/assessment/${quiz.gap.id}`, 'POST', {
        answers: quiz.answers,
        token: quiz.token,
      })
      onChange(updated)
      setResult(updated.readiness.gaps.find((g) => g.id === quiz.gap.id))
      setQuiz(null)
      window.scrollTo(0, 0)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  if (quiz) {
    const { questions, answers, gap } = quiz
    const question = questions[index]
    const final = index === questions.length - 1
    return (
      <section className="panel mx-auto max-w-3xl space-y-6">
        <div>
          <div className="flex items-center justify-between gap-2">
            <h2 className="title">{gap.skill}</h2>
            <button
              aria-label="Cancel quiz"
              className="rounded-lg p-2 hover:bg-violet-50"
              disabled={busy}
              onClick={() => {
                setQuiz(null)
                setError('')
              }}
            >
              <X size={19} />
            </button>
          </div>
          <p className="muted" aria-live="polite">
            {quiz.source} · Question {index + 1} of {questions.length} · Target{' '}
            {gap.target}%
          </p>
          <div className="mt-3 flex gap-2">
            {questions.map((q, i) => (
              <span
                key={q.q}
                className={`h-1.5 flex-1 rounded-full ${i <= index ? 'bg-violet-600' : 'bg-slate-100'}`}
              />
            ))}
          </div>
        </div>
        <fieldset key={index} disabled={busy} className="space-y-3">
          <legend className="mb-4 text-lg font-bold">{question.q}</legend>
          {question.options.map((option, j) => (
            <label
              key={j}
              className={`flex cursor-pointer items-center gap-3 rounded-xl border px-4 py-3.5 hover:bg-violet-50 ${answers[index] === j ? 'border-violet-500 bg-violet-50 text-violet-900' : 'border-slate-200'}`}
            >
              <input
                type="radio"
                name="answer"
                checked={answers[index] === j}
                className="size-4 shrink-0 accent-violet-600"
                onChange={() =>
                  setQuiz({
                    ...quiz,
                    answers: answers.map((value, k) =>
                      k === index ? j : value,
                    ),
                  })
                }
              />
              {option}
            </label>
          ))}
        </fieldset>
        {error && (
          <p role="alert" className="text-alert">
            {error}
          </p>
        )}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <button
            className="secondary"
            disabled={busy || !index}
            onClick={() => setIndex(index - 1)}
          >
            <ArrowLeft size={16} /> Back
          </button>
          <button
            className="primary"
            disabled={busy || answers[index] == null}
            onClick={() => (final ? submit() : setIndex(index + 1))}
          >
            {busy ? 'Saving…' : final ? 'Submit assessment' : 'Next question'}
            <ArrowRight size={16} />
          </button>
        </div>
      </section>
    )
  }

  return (
    <section className="space-y-4">
      {result && (
        <div className="panel space-y-3 !border-violet-200" role="status">
          <h2 className="title">
            {result.skill} · {result.score}%
          </h2>
          <p>
            {result.gap
              ? `You need ${result.gap} more points to reach your target.`
              : 'You met your skill target.'}{' '}
            Your career readiness is now <b>{r.score}%</b>.
          </p>
          {result.review.length > 0 && (
            <p className="text-sm">
              <b>Topics to review</b> · {result.review.join(', ')}
            </p>
          )}
          <p className="muted">{result.practice}</p>
          <div className="flex flex-wrap gap-3">
            <button
              className="primary"
              disabled={busy}
              onClick={() => start(result)}
            >
              <RotateCcw size={16} />
              Take another assessment
            </button>
            <button className="secondary" onClick={() => ask(result.skill)}>
              <Sparkles size={16} /> Ask coach about this skill
            </button>
            <button className="secondary" onClick={() => go('career')}>
              View readiness <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="title">Your skill assessments</h2>
          <p className="muted">
            Target {r.target}% per skill. Your latest attempt counts towards
            readiness.
          </p>
        </div>
        <b className="text-sm text-violet-700">
          {r.completed} of {r.gaps.length} completed
        </b>
      </div>
      {error && (
        <p role="alert" className="text-alert">
          {error}
        </p>
      )}
      {busy && <p role="status">Preparing your questions…</p>}
      <p className="muted">
        With Gemini enabled, each quiz requests fresh questions and checks for repeats. Without a Gemini key, practice questions can repeat.
      </p>
      <History />
      <div className="grid gap-4 md:grid-cols-2">
        {r.gaps.map((gap) => {
          const taken = gap.score != null
          const Icon = !taken
            ? CircleDashed
            : gap.gap
              ? BookOpenCheck
              : CheckCircle2
          return (
            <article key={gap.id} className="panel flex flex-col gap-4">
              <div className="flex items-center justify-between gap-2 text-sm text-slate-600">
                <span className="flex items-center gap-2">
                  <Icon
                    size={18}
                    className={
                      taken && !gap.gap ? 'text-teal-600' : 'text-violet-600'
                    }
                  />{' '}
                  {gap.count} questions
                </span>
                <span className="rounded-lg bg-violet-50 px-2 py-1 text-xs font-bold text-violet-800">
                  {gap.weight}% weight
                </span>
              </div>
              <SkillBar gap={gap} />
              <p className="muted">
                {gap.review.length ? (
                  <>
                    <b>Review</b> · {gap.review.join(', ')}
                  </>
                ) : (
                  gap.topics.join(' · ')
                )}
              </p>
              <div className="mt-auto flex flex-wrap items-center gap-3">
                <button
                  className={taken ? 'secondary' : 'primary'}
                  disabled={busy}
                  onClick={() => start(gap)}
                >
                  {taken ? (
                    <>
                      <RotateCcw size={15} /> Retake
                    </>
                  ) : (
                    <>
                      Start quiz <ArrowRight size={15} />
                    </>
                  )}
                  <span className="sr-only"> for {gap.skill}</span>
                </button>
                {taken && (
                  <button className="text-link" onClick={() => ask(gap.skill)}>
                    Ask coach <Sparkles size={15} />
                  </button>
                )}
              </div>
            </article>
          )
        })}
      </div>
    </section>
  )
}

function History() {
  const [rows, setRows] = useState([])
  const [more, setMore] = useState(false)
  const [error, warn] = useState('')
  const [busy, setBusy] = useState(false)
  async function load(before) {
    setBusy(true)
    warn('')
    try {
      const result = await request(
        '/assessment-history' + (before ? '?before=' + before : ''),
      )
      setRows((old) => (before ? [...old, ...result.rows] : result.rows))
      setMore(result.more)
    } catch (e) {
      warn(e.message)
    } finally {
      setBusy(false)
    }
  }
  useEffect(() => {
    load()
  }, [])
  return (
    <div className="panel space-y-3">
      <h3 className="title">Assessment history</h3>
      {!busy && !rows.length && !error && (
        <p className="muted">
          Complete a quiz to see your scores and answers here.
        </p>
      )}
      {rows.map((row) => (
        <details
          key={row.id}
          className="rounded-xl border border-slate-200 p-3"
        >
          <summary className="cursor-pointer font-bold">
            <span className="float-right text-violet-700">{row.score}%</span>
            {row.skill}
            <span className="mt-1 block text-xs font-normal text-slate-600">
              {row.goal || 'General'} · {row.source} ·{' '}
              {new Date(row.at).toLocaleString()}
            </span>
          </summary>
          {row.details.map((d, i) => (
            <div key={i} className="mt-3 border-t pt-3 text-sm">
              <b>
                {i + 1}. {d.q}
              </b>
              <p className={d.passed ? 'text-teal-700' : 'text-rose-700'}>
                {d.passed ? 'Correct' : 'Incorrect'} · Your answer ·{' '}
                {d.selected}
              </p>
              {!d.passed && <p>Correct answer · {d.correct}</p>}
            </div>
          ))}
        </details>
      ))}
      {busy && <p>Loading attempts…</p>}
      {error && <p role="alert">{error}</p>}
      {(more || error) && (
        <button
          className="text-link"
          disabled={busy}
          onClick={() => load(rows.at(-1)?.id)}
        >
          {error ? 'Retry' : 'Older attempts'}
        </button>
      )}
    </div>
  )
}
