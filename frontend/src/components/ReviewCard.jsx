function HighlightedText({ text, query }) {
  if (!text) {
    return null
  }

  const terms = [
    ...new Set(
      query.toLowerCase().match(/[\p{L}\p{N}_]+/gu) || []
    ),
  ]

  if (terms.length === 0) {
    return text
  }

  const escapedTerms = terms.map((term) =>
    term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  )

  const pattern = new RegExp(
    `(${escapedTerms.join('|')})`,
    'giu'
  )

  const parts = text.split(pattern)

  return parts.map((part, index) =>
    terms.includes(part.toLowerCase()) ? (
      <mark
        key={index}
        className="bg-[#ead7c4] px-0.5 text-ink"
      >
        {part}
      </mark>
    ) : (
      <span key={index}>{part}</span>
    )
  )
}


function SentimentLabel({ sentiment }) {
  const normalized = sentiment?.toLowerCase()

  const styles = {
    positive: 'text-navy',
    negative: 'text-brown-deep',
    unknown: 'text-muted',
  }

  const label =
    normalized === 'positive'
      ? 'Positive'
      : normalized === 'negative'
        ? 'Negative'
        : 'Unknown'

  return (
    <span
      className={`text-[0.72rem] font-semibold uppercase tracking-[0.14em] ${
        styles[normalized] || styles.unknown
      }`}
    >
      {label}
    </span>
  )
}


function getSafeReviewUrl(value) {
  try {
    const url = new URL(value)

    if (['http:', 'https:'].includes(url.protocol)) {
      return url.href
    }
  } catch {
    return null
  }

  return null
}


export default function ReviewCard({
  review,
  query,
  method,
}) {
  const reviewUrl = getSafeReviewUrl(review.review_url)

  const score = Number(review.relevance_score)

  const formattedScore = Number.isFinite(score)
    ? method === 'bm25'
      ? score.toFixed(4)
      : score.toFixed(0)
    : '—'

  return (
    <article className="grid grid-cols-[2.5rem_minmax(0,1fr)] gap-x-3 border-b border-line py-6">
      <p className="pt-1 font-display text-xl text-brown">
        {review.rank}
      </p>

      <div className="min-w-0">
        <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
          <h3 className="font-display text-xl leading-tight font-medium text-navy">
            {review.critic_name || 'Unknown critic'}
          </h3>

          <SentimentLabel sentiment={review.sentiment} />
        </div>

        <p className="mt-1 text-[0.72rem] font-semibold uppercase tracking-[0.14em] text-muted">
          {review.publication_name || 'Unknown publication'}
        </p>

        <p className="mt-4 text-[1.05rem] leading-relaxed text-ink">
          <HighlightedText
            text={review.review_text}
            query={query}
          />
        </p>

        <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-muted">
          <span>
            Score{' '}
            <span className="font-semibold text-navy">
              {formattedScore}
            </span>
          </span>

          {review.original_score && (
            <span>Original {review.original_score}</span>
          )}

          {reviewUrl && (
            <a
              href={reviewUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-brown-deep underline decoration-[#d7b899] underline-offset-4 hover:text-navy"
            >
              Full review
            </a>
          )}
        </div>
      </div>
    </article>
  )
}
