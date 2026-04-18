import { useState } from 'react'
import { DataDisplay } from './components/DataDisplay'
import { LoginForm } from './components/LoginForm'

function App() {
  const [token, setToken] = useState<string | null>(null)

  return (
    <main className="min-h-screen bg-slate-100 px-4 py-10">
      <div className="mx-auto max-w-2xl space-y-6">
        <header className="space-y-2">
          <h1 className="text-3xl font-bold text-slate-900">
            Week 5 Movie App Migration
          </h1>
          <p className="text-slate-600">
            React + Vite + Tailwind + Flask JWT server
          </p>
        </header>

        {token === null ? (
          <LoginForm onToken={setToken} />
        ) : (
          <DataDisplay token={token} />
        )}
      </div>
    </main>
  )
}

export default App