import { useState } from 'react'
import {
  Bell, BookOpen, BriefcaseBusiness, ChartNoAxesCombined, ClipboardCheck, FileText,
  Briefcase, GraduationCap, LayoutDashboard, LogOut, Menu, MessagesSquare, Sparkles, UserRound, X,
} from 'lucide-react'

const routes = [
  ['top', 'Dashboard', LayoutDashboard],
  ['career', 'Career Readiness', ChartNoAxesCombined],
  ['assess', 'Skills Assessment', ClipboardCheck],
  ['coach', 'AI Career Coach', Sparkles],
  ['interview', 'AI Interview', Briefcase],
  ['details', 'My Profile & Academics', UserRound],
  ['portfolio', 'Projects & Certificates', BriefcaseBusiness],
  ['resume', 'Resume Builder', FileText],
  ['classroom', 'Classroom', BookOpen],
  ['mentor-support', 'Mentor Details', GraduationCap],
  ['messages', 'Messages', MessagesSquare],
  ['notifications', 'Notifications', Bell],
]

export default function StudentShell({ user, view, onSelect, onLogout, children }) {
  const [menu, setMenu] = useState(false)
  const label = routes.find(([id]) => id === view)?.[1]
  function go(id) {
    setMenu(false)
    onSelect(id)
  }

  return (
    <div className="min-h-screen bg-[#f6f7fc] text-[#211e40] lg:flex">
      <aside className="no-print bg-[#211749] text-white lg:sticky lg:top-0 lg:flex lg:h-dvh lg:w-64 lg:shrink-0 lg:flex-col lg:overflow-auto">
        <div className="flex items-center justify-between px-5 py-4 lg:py-7">
          <button onClick={() => go('top')} className="flex items-center gap-2 text-xl font-extrabold tracking-tight">
            <GraduationCap size={32} className="text-[#b7a4ff]" />
            <span>StudentPulse <span className="text-[#baa5ff]">AI</span></span>
          </button>
          <button aria-label="Navigation menu" aria-expanded={menu} className="lg:hidden" onClick={() => setMenu(!menu)}>
            {menu ? <X /> : <Menu />}
          </button>
        </div>
        <nav className={`flex-1 space-y-1 px-3 pb-4 lg:flex lg:flex-col ${menu ? 'block' : 'hidden'}`}>
          {routes.map(([id, title, Icon], index) => (
            <div key={id}>
              {[0, 5, 8].includes(index) && <p className="px-3 pt-5 pb-2 text-[11px] font-bold tracking-[.14em] text-[#b7afd8] uppercase">
                {index === 0 ? 'Overview' : index === 5 ? 'My portfolio' : 'Connect'}</p>}
              <button onClick={() => go(id)} aria-current={view === id ? 'page' : undefined}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[15px] font-medium transition-colors ${view === id ? 'bg-[#6945e4] text-white' : 'text-[#ece8ff] hover:bg-white/10'}`}>
                <Icon size={19} className={id === 'coach' && view !== id ? 'text-[#b89aff]' : ''} />{title}
              </button>
            </div>
          ))}
          <button onClick={onLogout} className="mt-5 flex w-full items-center gap-3 border-t border-white/10 px-3 pt-5 pb-2 text-[15px] text-violet-100 hover:text-white lg:mt-auto">
            <LogOut size={19} /> Log out
          </button>
        </nav>
      </aside>
      <main id="top" className="mx-auto min-w-0 flex-1 space-y-5 p-4 sm:p-7 xl:max-w-[1280px] xl:p-10">
        <header className="no-print flex items-center justify-between gap-3 pb-1">
          <h1 className="min-w-0 text-2xl font-bold tracking-tight wrap-anywhere sm:text-[30px]">
            {view === 'top' ? <>Welcome, <span className="text-[#6744d8]">{user.name.split(' ')[0]}!</span></> : label}
          </h1>
          <div className="flex shrink-0 items-center gap-3">
            <button className="rounded-full border border-slate-200 bg-white p-2.5 hover:bg-violet-50" onClick={() => go('notifications')} aria-label="View notifications"><Bell size={19} /></button>
            <button className="flex items-center gap-2 text-left" onClick={() => go('details')} aria-label="Open profile">
              {user.photo ? <img src={user.photo} alt="" className="size-10 rounded-full object-cover" /> :
                <span className="grid size-10 place-items-center rounded-full bg-[#e6dfff] font-bold text-violet-800">{user.name.slice(0, 1).toUpperCase()}</span>}
              <span className="hidden max-w-40 text-sm sm:block"><b className="block truncate">{user.name}</b><span className="text-slate-500">Student</span></span>
            </button>
          </div>
        </header>
        {children}
      </main>
    </div>
  )
}
