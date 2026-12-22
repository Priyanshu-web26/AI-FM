export default function Field({ label, ...props }) {
  return (
    <label className="block text-sm font-bold">
      {label}
      <input {...props} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal" />
    </label>
  )
}

export const button = 'rounded-lg bg-ink px-5 py-2.5 font-bold text-white disabled:opacity-50'
