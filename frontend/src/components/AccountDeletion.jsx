import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'

export default function AccountDeletion() {
  const navigate = useNavigate()
  const [confirming, setConfirming] = useState(false)
  const [error, setError] = useState('')

  async function removeAccount() {
    setError('')
    try {
      await api('/api/auth/me', { method: 'DELETE' })
      localStorage.removeItem('documind_token')
      navigate('/')
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section className="panel border-red-200/60">
      <h2 className="panel-title text-red-600">Danger zone</h2>
      {confirming ? (
        <div className="mt-4">
          <p className="text-sm leading-6 text-muted">This permanently removes your account, documents, conversations, quizzes, and uploaded files.</p>
          {error && <p className="mt-3 text-xs text-red-600">{error}</p>}
          <div className="mt-4 flex gap-2">
            <button className="rounded-xl bg-red-600 px-4 py-2.5 text-xs font-bold text-white" onClick={removeAccount}>Delete account permanently</button>
            <button className="secondary-button" onClick={() => setConfirming(false)}>Cancel</button>
          </div>
        </div>
      ) : (
        <button className="mt-4 rounded-xl border border-red-200 px-4 py-2.5 text-xs font-bold text-red-600" onClick={() => setConfirming(true)}>Delete account</button>
      )}
    </section>
  )
}
