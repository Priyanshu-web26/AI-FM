export default function StatusRow({ name, ok, loading, detail }) {
  const color = loading ? 'bg-slate-300' : ok ? 'bg-pulse' : 'bg-alert'
  return (
    <li className="flex items-center gap-4 py-4">
      <span className={`size-3 shrink-0 rounded-full ${color}`} aria-hidden="true" />
      <div>
        <p className="font-bold">{name}</p>
        <p className="text-sm text-slate-600">{loading ? 'Checking…' : detail}</p>
      </div>
    </li>
  )
}
