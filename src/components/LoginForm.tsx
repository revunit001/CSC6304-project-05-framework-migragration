import { useState } from 'react'

type LoginFormProps = {
  onToken: (token: string) => void
}

const SERVER_URL = import.meta.env.DEV
  ? 'http://localhost:8080'
  : 'https://michael-week5-server-bq2n3.sprites.app'

export function LoginForm({ onToken }: LoginFormProps) {
  const [key, setKey] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async () => {
    setLoading(true)
    setError('')

    try {
      const res = await fetch(`${SERVER_URL}/auth`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ key }),
      })

      if (!res.ok) {
        throw new Error('Invalid secret key')
      }

      const data: { token: string } = await res.json()
      onToken(data.token)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div>
        <h2 className="text-xl font-semibold text-slate-900">Authenticate</h2>
        <p className="mt-1 text-sm text-slate-600">
          Enter your Week 5 secret to get a JWT from the Flask server.
        </p>
      </div>

      <input
        className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
        type="password"
        value={key}
        onChange={(e) => setKey(e.target.value)}
        placeholder="Enter secret key"
      />

      <button
        className="rounded-lg bg-blue-600 px-4 py-2 font-medium text-white disabled:opacity-60"
        onClick={handleSubmit}
        disabled={loading || key.trim() === ''}
      >
        {loading ? 'Authenticating...' : 'Login'}
      </button>

      {error && <p className="text-sm text-red-600">{error}</p>}
    </div>
  )
}