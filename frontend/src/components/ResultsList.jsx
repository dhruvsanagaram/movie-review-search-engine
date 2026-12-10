import ReviewCard from './ReviewCard'

export default function ResultsList({
  searchResponse,
  loading,
}) {
  if (loading) {
    return (
      <p className="mt-10 border-l-4 border-brown pl-4 font-display text-2xl text-navy">
        Ranking reviews…
      </p>
    )
  }

  if (!searchResponse) {
    return null
  }

  const {
    query,
    method,
    movie_title,
    corpus_size,
    result_count,
    retrieval_time_ms,
    results,
    expansion_terms: expansionTerms = [],
    expanded_query: expandedQuery = query,
  } = searchResponse

  const methodLabel = method === 'bm25' ? 'BM25' : 'Keyword'
  const highlightQuery = expansionTerms.length
    ? expandedQuery
    : query

  return (
    <section className="mt-10">
      <h2 className="font-display text-3xl leading-tight font-medium text-navy">
        “{query}”
      </h2>

      <p className="mt-2 text-sm text-muted">
        {movie_title}
        {' · '}
        {methodLabel}
        {' · '}
        {result_count} {result_count === 1 ? 'result' : 'results'}
        {' · '}
        {corpus_size} reviews
        {' · '}
        {retrieval_time_ms.toFixed(2)} ms
      </p>

      {expansionTerms.length > 0 && (
        <div className="mt-4">
          <p className="text-[0.72rem] font-semibold uppercase tracking-[0.16em] text-brown-deep">
            Related terms
          </p>

          <p className="mt-2 text-sm text-ink">
            {expansionTerms.join('  ·  ')}
          </p>

          <p className="mt-2 text-sm text-muted">
            {expandedQuery}
          </p>
        </div>
      )}

      {results.length === 0 ? (
        <p className="mt-8 text-sm text-muted">
          Nothing in this film’s reviews matched. Try a broader topic.
        </p>
      ) : (
        <div className="mt-6 border-t border-line">
          {results.map((review) => (
            <ReviewCard
              key={review.review_id}
              review={review}
              query={highlightQuery}
              method={method}
            />
          ))}
        </div>
      )}
    </section>
  )
}
