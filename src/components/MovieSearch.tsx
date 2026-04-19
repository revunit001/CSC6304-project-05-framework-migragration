import { useState } from 'react'

type Movie = {
  id: number
  title?: string
  poster_path?: string | null
  release_date?: string
  vote_average?: number | null
  overview?: string
}

type MovieSearchProps = {
  token: string
}

const SERVER_URL = import.meta.env.DEV
  ? 'http://localhost:8080'
  : 'https://michael-week5-server-bq2n3.sprites.app'

const IMAGE_BASE_URL = 'https://image.tmdb.org/t/p/w500'

function formatReleaseDate(dateString?: string) {
  if (!dateString) {
    return 'Release date unavailable'
  }
  return dateString
}

export function MovieSearch({ token }: MovieSearchProps) {
  const [query, setQuery] = useState('')
  const [movies, setMovies] = useState<Movie[]>([])
  const [status, setStatus] = useState('Search for movies using live data from TMDB')
  const [loading, setLoading] = useState(false)

  const handleSearch = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const trimmed = query.trim()

    if (!trimmed) {
      setStatus('Please enter a movie title.')
      setMovies([])
      return
    }

    setLoading(true)
    setStatus('Loading...')
    setMovies([])

    try {
      const res = await fetch(
        `${SERVER_URL}/movies?query=${encodeURIComponent(trimmed)}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
          credentials: 'include',
        }
      )

      if (!res.ok) {
        throw new Error(`Request failed: ${res.status}`)
      }

      const data: { results?: Movie[] } = await res.json()
      const results = data.results ?? []

      if (results.length === 0) {
        setStatus('No movies found. Try another title.')
        setMovies([])
        return
      }

      setMovies(results.slice(0, 12))
      setStatus(`Showing ${Math.min(results.length, 12)} result(s) for "${trimmed}".`)
    } catch (error) {
      console.error(error)
      setStatus('Something went wrong while fetching movies. Please try again.')
      setMovies([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <header className="space-y-2 text-center">
        <h1 className="text-3xl font-bold text-white">🎬 Michael&apos;s Movie Mania 🍿</h1>
        <p className="text-slate-300">Search for movies using live data from TMDB</p>
      </header>

      <section className="rounded-2xl border border-slate-700 bg-red-950/60 p-4 shadow-lg">
        <form className="space-y-3" onSubmit={handleSearch}>
          <label htmlFor="movie-query" className="block font-semibold text-white">
            Movie Title
          </label>

          <div className="flex flex-col gap-3 sm:flex-row">
            <input
              id="movie-query"
              name="movie-query"
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter a movie title (e.g. Batman)"
              className="min-w-0 flex-1 rounded-xl border border-slate-600 bg-slate-900 px-4 py-3 text-white outline-none focus:border-red-500"
              required
            />

            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-red-600 px-5 py-3 font-bold text-white transition hover:bg-red-500 disabled:opacity-60"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>
      </section>

      <section aria-live="polite" className="min-h-6 text-slate-300">
        {loading ? (
          <div className="space-y-3 text-center">
            <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-slate-600 border-t-red-500" />
            <p>Loading...</p>
          </div>
        ) : (
          <p>{status}</p>
        )}
      </section>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {movies.map((movie) => {
          const posterPath = movie.poster_path
            ? `${IMAGE_BASE_URL}${movie.poster_path}`
            : null

          const title = movie.title || 'Untitled'
          const releaseDate = formatReleaseDate(movie.release_date)
          const rating =
            movie.vote_average !== undefined && movie.vote_average !== null
              ? movie.vote_average.toFixed(1)
              : 'N/A'
          const overview = movie.overview || 'No overview available.'

          return (
            <article
              key={movie.id}
              className="overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 shadow-lg"
            >
              {posterPath ? (
                <img
                  className="aspect-[2/3] w-full object-cover"
                  src={posterPath}
                  alt={`Poster for ${title}`}
                />
              ) : (
                <div className="grid aspect-[2/3] place-items-center bg-slate-950 p-4 text-center text-slate-400">
                  No poster available
                </div>
              )}

              <div className="space-y-3 p-4">
                <h2 className="text-xl font-semibold text-white">{title}</h2>
                <div className="text-sm text-slate-400">
                  Release: {releaseDate} | Rating: {rating}
                </div>
                <p className="text-sm leading-6 text-slate-200">{overview}</p>
              </div>
            </article>
          )
        })}
      </section>

      <footer className="space-y-2 pt-4 text-center text-sm text-slate-400">
        <p>CSC6304 Week 5 Project</p>
        <p>This product uses the TMDB API but is not endorsed or certified by TMDB.</p>
      </footer>
    </div>
  )
}