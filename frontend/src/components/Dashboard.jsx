export const card = 'rounded-2xl bg-white p-5 shadow-md'

export function Shell({ user, links, active, onSelect, onLogout, children }) {
  return (
    <div className="min-h-screen bg-violet-50 md:flex">
      <aside className="bg-linear-to-b from-[#160f45] to-[#3b1784] p-4 text-white md:w-60 md:shrink-0">
        <p className="text-xl font-bold">🎓 StudentPulse <span className="text-violet-400">AI</span></p>
        <nav className="mt-6 flex flex-wrap gap-2 md:flex-col">
          {links.map(([id, label]) => <button key={id} onClick={() => onSelect(id)} aria-current={active === id}
            className={`rounded-lg px-3 py-2 text-left hover:bg-violet-600 ${active === id ? 'bg-violet-600' : ''}`}>{label}</button>)}
          <button onClick={onLogout} className="rounded-lg px-3 py-2 text-left hover:bg-violet-600">Log out</button>
        </nav>
      </aside>
      <main id="top" className="min-w-0 flex-1 space-y-5 p-6">
        <header className="flex items-center gap-4">
          {user.photo && <img src={user.photo} alt="Profile" className="size-16 rounded-full object-cover" />}
          <div>
          <h1 className="text-3xl font-bold">Welcome, <span className="text-violet-600">{user.name}!</span> 👋</h1>
          <p className="capitalize text-slate-600">{user.role}</p>
          </div>
        </header>
        {children}
      </main>
    </div>
  )
}

export const Stats = ({ items }) => (
  <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
    {items.map(([label, value]) => (
      <div key={label} className={card}><p className="text-3xl font-bold text-violet-700">{value}</p><p>{label}</p></div>
    ))}
  </div>
)

export function Distribution({ students }) {
  const levels = ['Ready', 'Improving', 'Needs support']
  return (
    <section id="analytics" className={card}>
      <h2 className="text-xl font-bold">Readiness distribution</h2>
      {levels.map((level) => {
        const n = students.filter((s) => s.readiness.level === level).length
        return (
          <label key={level} className="mt-3 block">{level}: {n}
            <progress className="block w-full accent-violet-600" value={n} max={students.length || 1} />
          </label>
        )
      })}
    </section>
  )
}
