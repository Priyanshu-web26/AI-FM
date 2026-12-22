export async function request(path, method = 'GET', body) {
  const token = localStorage.getItem('token')
  const isForm = body instanceof FormData
  const res = await fetch(`/api${path}`, {
    method,
    headers: {
      ...(!isForm && { 'Content-Type': 'application/json' }),
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: isForm ? body : body && JSON.stringify(body),
    signal: AbortSignal.timeout(path.startsWith('/assessment/') || path.startsWith('/career-chat') || path.startsWith('/interview') ? 90000 : 30000),
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw Object.assign(new Error(data.error || 'Server is not reachable'), { status: res.status })
  return data
}

export const getHealth = () => request('/health')

export async function openFile(path) {
  const res = await fetch(`/api${path}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } })
  if (!res.ok) throw new Error('File not found')
  window.open(URL.createObjectURL(await res.blob()), '_blank')
}
