function Score({ label, value }) {
  return (
    <div className="min-w-0">
      <p className="font-display text-3xl leading-none text-navy">
        {value}
      </p>
      <p className="mt-2 text-[0.72rem] font-semibold uppercase tracking-[0.14em] text-brown-deep">
        {label}
      </p>
    </div>
  )
}

export default function MovieInfo({ movie, posterUrl }) {
  if (!movie) {
    return null
  }

  const year = movie.release_date?.slice(0, 4)

  const formatScore = (score) =>
    score == null ? '—' : `${Math.round(score)}`

  return (
    <section className="mt-8 border-t border-line pt-6">
      <div className="flex flex-col gap-5 sm:flex-row sm:items-start sm:gap-6">
        {posterUrl && (
          <img
            src={posterUrl}
            alt={`${movie.title} poster`}
            className="w-32 shrink-0 border border-line bg-cream sm:w-36"
          />
        )}

        <div className="min-w-0 flex-1">
          <p className="text-[0.72rem] font-semibold uppercase tracking-[0.18em] text-brown">
            Now reading
          </p>

          <h2 className="mt-2 font-display text-4xl leading-none font-medium text-navy">
            {movie.title}
          </h2>

          <p className="mt-3 text-sm text-muted">
            {[year, movie.director, movie.genre]
              .filter(Boolean)
              .join('  ·  ')}
          </p>

          {movie.synopsis && (
            <p className="mt-4 max-w-2xl text-sm leading-relaxed text-ink">
              {movie.synopsis}
            </p>
          )}

          <div className="mt-6 flex gap-8 border-t border-line pt-4">
            <Score
              label="Critics"
              value={formatScore(movie.critic_score)}
            />
            <Score
              label="Audience"
              value={formatScore(movie.audience_score)}
            />
            <Score
              label="Reviews"
              value={movie.review_count ?? '—'}
            />
          </div>
        </div>
      </div>
    </section>
  )
}
