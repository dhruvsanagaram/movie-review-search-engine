import { useEffect, useRef, useState } from 'react'
import { getMovies } from '../api'

function movieLabel(movie) {
  const year = movie.release_date?.slice(0, 4)
  return year ? `${movie.title} (${year})` : movie.title
}

export default function MovieSelector({
  selectedMovie,
  onMovieChange,
  disabled = false,
}) {
  const [inputValue, setInputValue] = useState('')
  const [chosen, setChosen] = useState(null)
  const [matches, setMatches] = useState([])
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [searchError, setSearchError] = useState(null)
  const [highlight, setHighlight] = useState(0)
  const containerRef = useRef(null)
  const optionRefs = useRef([])

  const chosenLabel = chosen ? movieLabel(chosen) : ''
  const query = inputValue.trim()
  const searching = query.length > 0 && query !== chosenLabel

  useEffect(() => {
    if (!searching) {
      setMatches([])
      setLoading(false)
      setSearchError(null)
      return
    }

    let active = true
    setLoading(true)
    setMatches([])

    const timer = setTimeout(async () => {
      try {
        const data = await getMovies(query)

        if (!active) return

        setMatches(data.movies)
        setHighlight(0)
        setSearchError(null)
      } catch (err) {
        if (!active) return

        setMatches([])
        setSearchError(err.message)
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }, 200)

    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [query, searching])

  useEffect(() => {
    function handlePointerDown(event) {
      if (!containerRef.current?.contains(event.target)) {
        setOpen(false)
      }
    }

    document.addEventListener('pointerdown', handlePointerDown)

    return () => {
      document.removeEventListener('pointerdown', handlePointerDown)
    }
  }, [])

  useEffect(() => {
    optionRefs.current[highlight]?.scrollIntoView({
      block: 'nearest',
    })
  }, [highlight, matches])

  function selectMovie(movie) {
    setChosen(movie)
    setInputValue(movieLabel(movie))
    setMatches([])
    setOpen(false)
    setSearchError(null)
    onMovieChange(movie.movie_id)
  }

  function handleInputChange(value) {
    setInputValue(value)
    setOpen(true)

    const nextQuery = value.trim()
    const label = chosen ? movieLabel(chosen) : ''

    if (nextQuery && nextQuery !== label) {
      setLoading(true)
      setSearchError(null)
      setMatches([])
    }

    if (chosen && value !== label) {
      setChosen(null)

      if (selectedMovie) {
        onMovieChange('')
      }
    }
  }

  function handleKeyDown(event) {
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setOpen(true)
      setHighlight((index) =>
        Math.min(index + 1, Math.max(matches.length - 1, 0))
      )
      return
    }

    if (event.key === 'ArrowUp') {
      event.preventDefault()
      setOpen(true)
      setHighlight((index) => Math.max(index - 1, 0))
      return
    }

    if (event.key === 'Enter' && open && matches[highlight]) {
      event.preventDefault()
      selectMovie(matches[highlight])
      return
    }

    if (event.key === 'Escape') {
      setOpen(false)
    }
  }

  const showResults = open && searching

  return (
    <div ref={containerRef}>
      <label
        htmlFor="movie-selector"
        className="mb-1.5 block text-[0.72rem] font-semibold uppercase tracking-[0.16em] text-brown-deep"
      >
        Film
      </label>

      <div className="relative">
        <input
          id="movie-selector"
          type="text"
          role="combobox"
          aria-expanded={showResults}
          aria-controls="movie-selector-results"
          aria-autocomplete="list"
          value={inputValue}
          onChange={(event) =>
            handleInputChange(event.target.value)
          }
          onFocus={() => setOpen(true)}
          onKeyDown={handleKeyDown}
          placeholder="Search by title..."
          disabled={disabled}
          className="w-full border border-line bg-cream px-3 py-3 pr-20 text-ink outline-none placeholder:text-[#9a8d80] focus:border-navy disabled:bg-paper"
        />

        {loading && (
          <span className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-xs tracking-wide text-muted uppercase">
            Looking
          </span>
        )}

        {showResults && (
          <ul
            id="movie-selector-results"
            role="listbox"
            className="absolute z-10 mt-1 max-h-64 w-full overflow-y-auto border border-line bg-cream py-1 shadow-[0_12px_30px_rgba(20,33,61,0.12)]"
          >
            {loading && (
              <li className="px-3 py-2.5 text-sm text-muted">
                Searching titles…
              </li>
            )}

            {!loading && searchError && (
              <li className="px-3 py-2.5 text-sm text-brown-deep">
                {searchError}
              </li>
            )}

            {!loading && !searchError && matches.length === 0 && (
              <li className="px-3 py-2.5 text-sm text-muted">
                No films found
              </li>
            )}

            {!loading && !searchError && matches.map((movie, index) => (
              <li key={movie.movie_id}>
                <button
                  type="button"
                  role="option"
                  aria-selected={index === highlight}
                  ref={(element) => {
                    optionRefs.current[index] = element
                  }}
                  onMouseEnter={() => setHighlight(index)}
                  onClick={() => selectMovie(movie)}
                  className={`w-full px-3 py-2 text-left text-sm ${
                    index === highlight
                      ? 'bg-navy text-cream'
                      : 'bg-cream text-ink'
                  }`}
                >
                  {movieLabel(movie)}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
