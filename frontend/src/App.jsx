
import { useEffect, useState } from 'react'

import {
  getMovieDetails,
  getMoviePoster,
  searchReviews,
} from './api'

import Header from './components/Header'
import MovieSelector from './components/MovieSelector'
import MovieInfo from './components/MovieInfo'
import SearchBar from './components/SearchBar'
import MethodSelector from './components/MethodSelector'
import ResultsList from './components/ResultsList'


export default function App() {

  const [selectedMovie, setSelectedMovie] = useState('')
  const [movieDetails, setMovieDetails] = useState(null)
  const [posterUrl, setPosterUrl] = useState(null)

  const [query, setQuery] = useState('')
  const [method, setMethod] = useState('bm25')
  const [topK, setTopK] = useState(10)
  const [searchResponse, setSearchResponse] = useState(null)

  const [detailsLoading, setDetailsLoading] = useState(false)
  const [searchLoading, setSearchLoading] = useState(false)

  const [error, setError] = useState(null)


  useEffect(() => {
    if (!selectedMovie) {
      return
    }

    let active = true

    async function loadMovieDetails() {
      setDetailsLoading(true)
      setPosterUrl(null)

      const posterPromise = getMoviePoster(selectedMovie)
        .then((data) => data.poster_url)
        .catch(() => null)

      try {
        const data = await getMovieDetails(
          selectedMovie
        )

        if (active) {
          setMovieDetails(data)
        }

      } catch (err) {
        if (active) {
          setError(
            `Unable to load movie details. ${err.message}`
          )
        }

      } finally {
        if (active) {
          setDetailsLoading(false)
        }
      }

      const nextPosterUrl = await posterPromise

      if (active) {
        setPosterUrl(nextPosterUrl)
      }
    }

    loadMovieDetails()

    return () => {
      active = false
    }
  }, [selectedMovie])


  function handleMovieChange(movieId) {
    setSelectedMovie(movieId)
    setMovieDetails(null)
    setPosterUrl(null)
    setDetailsLoading(Boolean(movieId))
    setSearchResponse(null)
    setError(null)
  }


  async function handleSearch() {
    if (
      !selectedMovie ||
      !movieDetails ||
      !query.trim() ||
      searchLoading
    ) {
      return
    }

    setSearchLoading(true)
    setError(null)
    setSearchResponse(null)

    try {
      const data = await searchReviews(
        selectedMovie,
        query.trim(),
        method,
        topK
      )

      setSearchResponse(data)

    } catch (err) {
      setError(`Search failed. ${err.message}`)

    } finally {
      setSearchLoading(false)
    }
  }


  return (
    <div className="min-h-screen bg-paper text-ink">

      <Header />

      <main className="mx-auto max-w-3xl px-5 py-8">

        {error && (
          <p
            role="alert"
            className="mb-6 border-l-4 border-brown bg-cream px-4 py-3 text-sm text-brown-deep"
          >
            {error}
          </p>
        )}

        <section className="grid gap-5 border-b border-line pb-6 md:grid-cols-2 md:items-start">
          <MovieSelector
            selectedMovie={selectedMovie}
            onMovieChange={handleMovieChange}
            disabled={searchLoading}
          />

          <SearchBar
            query={query}
            onQueryChange={setQuery}
            onSearch={handleSearch}
            loading={searchLoading}
            disabled={
              !selectedMovie ||
              !movieDetails ||
              detailsLoading
            }
          />
        </section>

        <div className="mt-5 flex flex-wrap items-end justify-between gap-4">
          <MethodSelector
            method={method}
            onMethodChange={setMethod}
            disabled={searchLoading}
          />

          <div>
            <label
              htmlFor="top-k"
              className="mb-2 block text-[0.72rem] font-semibold uppercase tracking-[0.16em] text-brown-deep"
            >
              Show
            </label>

            <select
              id="top-k"
              value={topK}
              onChange={(event) =>
                setTopK(Number(event.target.value))
              }
              disabled={searchLoading}
              className="border border-line bg-cream px-3 py-2 text-sm text-ink outline-none focus:border-navy"
            >
              <option value={5}>5 reviews</option>
              <option value={10}>10 reviews</option>
              <option value={20}>20 reviews</option>
              <option value={50}>50 reviews</option>
            </select>
          </div>
        </div>

        {detailsLoading ? (
          <p className="mt-8 font-display text-2xl text-navy">
            Opening the film…
          </p>
        ) : (
          <MovieInfo
            movie={movieDetails}
            posterUrl={posterUrl}
          />
        )}

        {!selectedMovie && !detailsLoading && !searchResponse && !searchLoading && (
          <p className="mt-10 max-w-lg font-display text-[1.7rem] leading-snug text-navy">
            Choose a film, then search its reviews for a theme, a performance, or a scene.
          </p>
        )}

        <ResultsList
          searchResponse={searchResponse}
          loading={searchLoading}
        />

      </main>

      <footer className="mt-8 border-t border-line">
        <div className="mx-auto flex max-w-3xl flex-col gap-1 px-5 py-5 text-sm text-muted sm:flex-row sm:justify-between">
          <p>CS410 — Information Retrieval</p>
          <p>BM25 and keyword matching</p>
        </div>
      </footer>

    </div>
  )
}
