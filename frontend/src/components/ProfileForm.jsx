import { useEffect, useState } from 'react'
import { api } from '../api'

export default function ProfileForm() {
  const [name, setName] = useState('')
  const [status, setStatus] = useState('')
  useEffect(() => {
    api('/api/auth/me').then(user => setName(user.name)).catch(() => {})
  }, [])

  async function submit(event) {
    event.preventDefault()
    setStatus('')
    try {
      await api('/api/auth/me', { method: 'PATCH', body: JSON.stringify({ name }) })
      setStatus('Profile updated.')
    } catch (error) {
      setStatus(error.message)
    }
  }

  return (
    <form onSubmit={submit} className="panel">
      <h2 className="panel-title">Profile</h2>
      <label className="field mt-4">Display name
        <input value={name} onChange={event => setName(event.target.value)} minLength={2} required />
      </label>
      {status && <p className="mt-3 text-xs text-muted">{status}</p>}
      <button className="primary-button mt-4" type="submit">Save profile</button>
    </form>
  )
}
