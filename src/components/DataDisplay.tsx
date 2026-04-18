import { useState } from 'react'

type Item = {
  id: number
  title: string
}

type DataResponse = {
  message: string
  items: Item[]
}

type DataDisplayProps = {
  token: string
}

const SERVER_URL = import.meta.env.DEV
  ? 'http://localhost:8080'
  : 'https://YOUR-SPRITE-NAME.spriteapp.io'

export function DataDisplay({ token }: DataDisplayProps) {
  const [data, setData] = useState<DataResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const fetchData = async () => {
    setLoading(true)
    setError('')

    try {
      const res = await fetch(`${SERVER_URL}/data`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
        credentials: 'include',
      })

      if (!res.ok) {
        throw new Error(`Request failed: ${res.status}`)
      }

      const json: DataResponse = await res.json()
      setData(json)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch data')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-center gap-3">
        <button
          className="rounded-lg bg-green-600 px-4 py-2 font-medium text-white disabled:opacity-60"
          onClick={fetchData}
          disabled={loading}
        >
          {loading ? 'Loading...' : 'Fetch Protected Data'}
        </button>
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      {data && (
        <div className="space-y-4">
          <p className="font-medium text-slate-800">{data.message}</p>
          <ul className="space-y-3">
            {data.items.map((item) => (
              <li
                key={item.id}
                className="rounded-xl border border-slate-200 bg-slate-50 p-4"
              >
                {item.title}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}