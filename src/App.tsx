import { useState } from 'react'
import { LoginForm } from './components/LoginForm'
import { MovieSearch } from './components/MovieSearch'

function App() {
  const [token, setToken] = useState<string | null>(null)

  return (
    <main className="min-h-screen bg-gradient-to-b from-red-950 via-black to-black px-4 py-10">
      <div className="mx-auto max-w-6xl space-y-6">
        {token === null ? (
          <LoginForm onToken={setToken} />
        ) : (
          <MovieSearch token={token} />
        )}
      </div>
    </main>
  )
}

export default App