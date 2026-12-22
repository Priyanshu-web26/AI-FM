import { ArrowRight, Award, BriefcaseBusiness, CalendarCheck, ChartNoAxesCombined, CheckCircle2, ChevronRight,
  ClipboardCheck, GraduationCap, Lightbulb, Sparkles, Target } from 'lucide-react'

export function Overview({ user, go, ask }) {
  const { profile, careerGoal, readiness: r } = user
  const stats = [
    ['CGPA', profile.cgpa ?? '—', GraduationCap, 'bg-violet-100 text-violet-700', 'details'],
    ['Attendance', profile.attendance != null ? `${profile.attendance}%` : '—', CalendarCheck, 'bg-teal-50 text-teal-700', 'details'],
    ['Projects', user.projectCount, BriefcaseBusiness, 'bg-orange-50 text-orange-700', 'portfolio'],
    ['Certificates', user.certCount, Award, 'bg-blue-50 text-blue-700', 'portfolio'],
  ]
  const next = r.gaps.find((g) => g.skill === r.weaknesses[0]) || r.gaps.find((g) => g.score == null)
  return (
    <>
      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
        {stats.map(([label, value, Icon, color, view]) => (
          <button key={label} className="panel flex flex-wrap items-center gap-3 !p-4 text-left hover:border-violet-300" onClick={() => go(view)}>
            <span className={`rounded-xl p-2.5 ${color}`}><Icon size={22} /></span>
            <span><span className="muted block">{label}</span><b className="text-2xl">{value}</b></span>
          </button>
        ))}
      </div>
      {careerGoal ? (
        <div className="grid gap-5 xl:grid-cols-[1.45fr_1fr]">
          <section className="panel">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="title">Skill progress</h2>
              <button className="text-link" onClick={() => go('career')}>View readiness <ArrowRight size={16} /></button>
            </div>
            <p className="muted mt-1">Target {r.target}% in each skill</p>
            <div className="mt-5 space-y-5">{r.gaps.map((gap) => <SkillBar key={gap.id} gap={gap} />)}</div>
          </section>
          <section className="panel flex flex-col items-start gap-3">
            <span className="rounded-xl bg-[#efe9ff] p-3 text-violet-700"><Target /></span>
            <h2 className="title">{!next ? 'Put your skills to work' : next.score == null ? 'Assess your next skill' : 'Improve first'}</h2>
            {next && <p className="font-bold text-[#5935bf]">{next.skill}</p>}
            <p className="muted">{!next ? r.project : next.score == null ? `Answer ${next.count} questions to find out where you stand. This skill accounts for ${next.weight}% of your skills score.` : next.practice}</p>
            <button className="primary" onClick={() => go(next ? 'assess' : 'portfolio')}>{next ? 'View assessments' : 'Add a project'} <ArrowRight size={16} /></button>
            <button className="text-link mt-auto pt-2" onClick={() => ask(next?.skill)}><Sparkles size={16} /> Ask for a study plan</button>
          </section>
        </div>
      ) : <section className="panel">
        <h2 className="title">Your career journey</h2>
        <div className="mt-5 grid gap-6 sm:grid-cols-3">
          {[
            [ClipboardCheck, 'Assess your skills', 'Take four short quizzes based on the role you choose.'],
            [ChartNoAxesCombined, 'See your readiness', 'Check your strengths and find the topics worth revisiting.'],
            [Sparkles, 'Talk to your coach', 'Ask for a study plan, interview practice or a project idea.'],
          ].map(([Icon, title, desc]) => (
            <div key={title}><Icon className="mb-3 text-[#7048de]" size={25} /><h3 className="font-bold">{title}</h3><p className="muted mt-1">{desc}</p></div>
          ))}
        </div>
      </section>}
    </>
  )
}

export function SkillBar({ gap }) {
  const missing = gap.score == null
  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-1 text-sm">
        <span className="font-semibold">{gap.skill}</span>
        <span className={missing ? 'text-slate-500' : gap.gap ? 'font-semibold text-amber-800' : 'font-semibold text-teal-700'}>
          {missing ? 'Not assessed' : `${gap.score}%${gap.gap ? ' · ' + gap.gap + ' pts to target' : ' · On target'}`}
        </span>
      </div>
      <div className="relative h-2 rounded-full bg-[#eeedf6]">
        <div className={`h-full rounded-full ${gap.gap ? 'bg-amber-400' : 'bg-teal-500'}`} style={{ width: `${gap.score || 0}%` }} />
        <div className="absolute -top-0.5 h-3 w-0.5 bg-slate-400" style={{ left: `${gap.target}%` }} />
      </div>
    </div>
  )
}

export default function CareerAnalysis({ user, go, ask }) {
  const r = user.readiness
  const weak = r.weaknesses.map((skill) => r.gaps.find((g) => g.skill === skill))
  const pending = r.gaps.filter((g) => g.score == null)
  return (
    <div className="grid items-start gap-5 xl:grid-cols-[1.35fr_1fr]">
      <section className="panel space-y-5">
        <div><h2 className="title">Skills to improve</h2>
          <p className="muted mt-1">Target {r.target}% per skill. Larger gaps in higher-weight skills come first.</p></div>
        {weak.map((gap) => (
          <div className="space-y-3 rounded-xl border border-amber-200 p-4" key={gap.id}>
            <SkillBar gap={gap} />
            {gap.review.length > 0 && <p className="text-sm"><b>Review</b> · {gap.review.join(', ')}</p>}
            <p className="muted">{gap.practice}</p>
            <button className="text-link" onClick={() => ask(gap.skill)}><Sparkles size={15} /> Get a study plan</button>
          </div>
        ))}
        {!weak.length && <p className="rounded-xl bg-violet-50 p-4 text-sm">
          {r.completed ? 'All assessed skills meet the target.' : 'Take your first quiz to see specific topics to practise.'}</p>}
        {pending.length > 0 && <div className="space-y-2">
          <h3 className="font-bold">Still to assess</h3>
          {pending.map((g) => <div className="flex items-center justify-between gap-4 text-sm" key={g.id}>
            <span>{g.skill}</span><span className="whitespace-nowrap text-slate-600">{g.weight}% weight</span>
          </div>)}
        </div>}
        {r.strengths.length > 0 && <div className="space-y-2">
          <h3 className="font-bold">Strengths</h3>
          {r.strengths.map((skill) => <p key={skill} className="flex items-center gap-2 text-sm text-teal-700"><CheckCircle2 size={16} />{skill}</p>)}
        </div>}
        <button className="primary" onClick={() => go('assess')}>Open assessments <ArrowRight size={16} /></button>
      </section>
      <div className="space-y-5">
        <section className="panel space-y-3">
          <h2 className="title">How your score adds up</h2>
          {r.breakdown.map((row) => (
            <div key={row.label} className="flex justify-between gap-4 text-sm"><span>{row.label}</span><span><b>{row.earned}</b> / {row.max} pts</span></div>
          ))}
          <p className="muted border-t border-slate-200 pt-3">Your skill scores are weighted for {user.careerGoal || 'general readiness'}. Unassessed skills earn no points yet. Your total is rounded to the nearest percent.</p>
          {r.tips.map((tip) => <p className="muted" key={tip}>{tip}</p>)}
        </section>
        {r.project ? <section className="panel space-y-3">
          <h2 className="title flex items-center gap-2"><Lightbulb size={22} className="text-violet-600" /> Project idea</h2>
          <p className="muted">{r.project}</p>
          <button className="text-link" onClick={() => go('portfolio')}>Go to portfolio <ChevronRight size={15} /></button>
        </section> : <section className="panel space-y-3">
          <h2 className="title">Suggested roles</h2>
          {r.roles.map((item) => <p key={item.role}>{item.role} · {item.match}%</p>)}
        </section>}
      </div>
    </div>
  )
}
