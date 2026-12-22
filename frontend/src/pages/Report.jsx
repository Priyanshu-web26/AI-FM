
export default function Report({ student: s, projects, onClose }) {
  const r = s.readiness
  const d = s.details || {}
  return (
    <article id="report" className="space-y-3 rounded-2xl bg-white p-6 shadow-md">
      <div className="no-print flex gap-4">
        <button className="rounded-lg bg-ink px-4 py-2 font-bold text-white" onClick={() => window.print()}>Download PDF</button>
        <button className="underline" onClick={onClose}>Close report</button>
      </div>
      <h2 className="text-2xl font-bold">StudentPulse AI: Student Report</h2>
      <p>{s.name} | {s.email} | {s.phone} | Generated {new Date().toLocaleDateString()}</p>
      <h3 className="font-bold">Academic performance</h3>
      <p>{d.college || '-'} | {d.course || '-'} | Semester {d.semester || '-'} | CGPA {s.profile.cgpa ?? '-'} | Attendance {s.profile.attendance ?? '-'}%</p>
      <p>10th: {d.tenthPercent ?? '-'}% | 12th: {d.twelfthPercent ?? '-'}% ({d.twelfthSubjects || '-'})</p>
      {Object.entries(s.semesters || {}).map(([n, v]) => <p key={n}>Semester {n}: SGPA {v.sgpa}, attendance {v.attendance}%</p>)}
      <h3 className="font-bold">Skills assessment</h3>
      <p>Career goal · {s.careerGoal || 'General assessment'}</p>
      {r.gaps.map((g) => <p key={g.id}>{g.skill}: {g.score == null ? 'Not taken' : g.score + '%'} · Target {g.target}% {g.review.length ? '· Review ' + g.review.join(', ') : ''}</p>)}
      <h3 className="font-bold">Projects</h3>
      {projects.length === 0 && <p>None added.</p>}
      {projects.map((p) => <p key={p.id}>{p.title} ({p.tech}): {p.github}</p>)}
      <h3 className="font-bold">Career readiness (rule-based)</h3>
      <p>Score {r.score}% ({r.level}) | Dropout risk: {r.risk.level}</p>
      <p>Strengths: {r.strengths.join(', ') || '-'} | Weaknesses: {r.weaknesses.join(', ') || '-'}</p>
      {s.careerGoal ? <p>Suggested project · {r.project}</p> : <p>Top roles: {r.roles.map((x) => `${x.role} ${x.match}%`).join(', ') || '-'}</p>}
      {r.roadmap.map((step) => <p key={step}>{step}</p>)}
      <p>Suggestions: {r.tips.join(' ') || '-'}</p>
    </article>
  )
}
