import { card } from '../components/Dashboard.jsx'
import { button } from '../components/Field.jsx'
import { request } from '../services/api.js'

export default function Pending({ user, onChange }) {
  const rejected = user.status === 'rejected'
  return (
    <section className={`${card} max-w-xl`}>
      <h2 className="text-xl font-bold">{rejected ? 'Verification rejected' : 'Awaiting admin verification'}</h2>
      <p className="mt-2">
        {rejected
          ? 'The admin could not verify your document. Please contact the admin.'
          : 'Your verification document is submitted. The dashboard unlocks and students can see you once an admin approves your account.'}
      </p>
      {!rejected && (
        <button className={`${button} mt-4`} onClick={() => request('/me').then(onChange).catch(() => {})}>Check status</button>
      )}
    </section>
  )
}
