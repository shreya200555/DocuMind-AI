import { useState } from 'react'
import { api } from '../api'

export default function PasswordForm() {
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [status, setStatus] = useState('')

  async function submit(event) {
    event.preventDefault()
    setStatus('')
    try {
      await api('/api/auth/change-password', {
        method: 'POST',
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
      })
      setCurrentPassword('')
      setNewPassword('')
      setStatus('Password changed.')
    } catch (error) {
      setStatus(error.message)
    }
  }

  return (
    <form onSubmit={submit} className="panel">
      <h2 className="panel-title">Password</h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <label className="field">Current password
          <input type="password" value={currentPassword} onChange={event => setCurrentPassword(event.target.value)} minLength={8} required />
        </label>
        <label className="field">New password
          <input type="password" value={newPassword} onChange={event => setNewPassword(event.target.value)} minLength={8} required />
        </label>
      </div>
      {status && <p className="mt-3 text-xs text-muted">{status}</p>}
      <button className="primary-button mt-4" type="submit">Change password</button>
    </form>
  )
}
