import hero from '../assets/hero.jpg'
import student from '../assets/student.jpg'
import mentor from '../assets/mentor.jpg'

const stats = [['10,000+', 'Students'], ['500+', 'Mentors'], ['16', 'Career Paths'], ['95%', 'Success Rate']]
const roles = [
  ['student', 'Student', student, 'Track your performance, build skills, take assessments, work on projects, and get AI-powered career guidance.'],
  ['mentor', 'Mentor', mentor, 'Guide students, review their progress, assign tasks, and help them grow professionally.'],
]
const features = ['⚡ AI-Powered Insights', '📊 Skill Development', '🎯 Career Guidance', '👥 Expert Mentorship', '💼 Project Portfolio', '🏆 Placement Readiness']
const go = (id) => document.getElementById(id).scrollIntoView({ behavior: 'smooth' })

export default function Landing({ onStart }) {
  return (
    <div id="home">
      <div className="bg-linear-to-br from-[#120a3d] via-[#24106b] to-[#5b21b6] text-white">
        <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 border-b border-white/15 px-6 py-4">
          <p className="text-2xl font-bold">🎓 StudentPulse <span className="text-violet-400">AI</span></p>
          <div className="flex gap-6 text-sm">
            {[['home', 'Home'], ['features', 'Features'], ['how', 'How It Works'], ['about', 'About']].map(([id, label]) => (
              <button key={id} onClick={() => go(id)} className="hover:underline">{label}</button>
            ))}
          </div>
          <button onClick={() => go('roles')} className="rounded-lg bg-violet-600 px-5 py-2 font-bold">Get Started →</button>
        </nav>
        <header className="mx-auto grid max-w-6xl items-center gap-6 px-6 py-8 lg:grid-cols-2">
          <div>
            <p className="inline-block rounded-full border border-white/20 bg-white/10 px-4 py-2 text-sm">✨ AI-Powered Student Success Platform</p>
            <h1 className="mt-5 text-4xl font-bold">Analyze • Learn • Grow • <span className="text-violet-400">Get Placed</span></h1>
            <p className="mt-4 text-violet-100">An intelligent platform that improves your academic performance, builds in-demand skills, tracks your progress, and connects you with expert mentors for career success.</p>
            <div className="mt-6 flex flex-wrap gap-4">
              <button onClick={() => go('features')} className="rounded-xl bg-white px-6 py-3 font-bold text-violet-700">Explore Features →</button>
              <button onClick={() => go('how')} className="rounded-xl border border-white/50 px-6 py-3 font-bold">▶ Watch Demo</button>
            </div>
            <dl className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-4">
              {stats.map(([n, label]) => <div key={label}><dt className="text-xl font-bold">{n}</dt><dd className="text-sm text-violet-200">{label}</dd></div>)}
            </dl>
          </div>
          <img src={hero} alt="Student with a laptop beside career readiness and skill gap cards" className="w-full rounded-3xl [mask-image:radial-gradient(closest-side,black_80%,transparent)]" />
        </header>
      </div>

      <section id="roles" className="mx-auto max-w-6xl px-6 py-10 text-center">
        <h2 className="text-3xl font-bold">Choose Your <span className="text-violet-600">Role</span></h2>
        <p className="mt-1">Join the platform based on your goal and start your journey</p>
        <div className="mt-6 grid gap-6 md:grid-cols-2">
          {roles.map(([role, title, img, text]) => (
            <button key={role} onClick={() => onStart(role)} className="flex items-center gap-4 overflow-hidden rounded-3xl border border-violet-200 bg-violet-50 p-4 text-left shadow-lg hover:border-violet-600">
              <img src={img} alt="" className="w-28 rounded-2xl sm:w-44" />
              <span className="flex-1">
                <span className="block text-2xl font-bold">{title}</span>
                <span className="mt-2 block text-sm">{text}</span>
              </span>
              <span className="rounded-full bg-violet-600 px-3 py-1 text-xl text-white">→</span>
            </button>
          ))}
        </div>
        <button onClick={() => onStart("admin")} className="mt-6 rounded-full border border-violet-300 px-6 py-2 font-bold text-violet-800 hover:bg-violet-50">Admin Login</button>
      </section>

      <ul id="features" className="mx-auto flex max-w-6xl flex-wrap justify-center gap-x-8 gap-y-3 px-6 py-6 text-sm font-bold">
        {features.map((f) => <li key={f}>{f}</li>)}
      </ul>
      <section id="how" className="mx-auto max-w-3xl px-6 py-8 text-center">
        <h2 className="text-2xl font-bold">How It Works</h2>
        <p className="mt-2">Choose your career goal, take short skill assessments and check your readiness. Ask your career coach for a study plan or connect with a mentor.</p>
      </section>
      <footer id="about" className="px-6 py-8 text-center text-sm">StudentPulse AI is an MCA academic project on student success and career readiness.</footer>
    </div>
  )
}
