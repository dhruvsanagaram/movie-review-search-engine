export default function SearchBar({
  query,
  onQueryChange,
  onSearch,
  loading,
  disabled,
}) {
  function handleSubmit(event) {
    event.preventDefault()

    if (!disabled && !loading && query.trim()) {
      onSearch()
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <label
        htmlFor="search-query"
        className="mb-1.5 block text-[0.72rem] font-semibold uppercase tracking-[0.16em] text-brown-deep"
      >
        Topic
      </label>

      <div className="flex flex-col gap-2 sm:flex-row">
        <input
          id="search-query"
          type="text"
          value={query}
          onChange={(event) =>
            onQueryChange(event.target.value)
          }
          placeholder="class, performance, ending..."
          disabled={disabled || loading}
          className="w-full border border-line bg-cream px-3 py-3 text-ink outline-none placeholder:text-[#9a8d80] focus:border-navy disabled:bg-paper"
        />

        <button
          type="submit"
          disabled={
            disabled || loading || !query.trim()
          }
          className="bg-brown px-5 py-3 text-sm font-semibold tracking-wide text-cream uppercase hover:bg-brown-deep disabled:bg-line disabled:text-[#8a7d70]"
        >
          {loading ? 'Ranking...' : 'Search'}
        </button>
      </div>
    </form>
  )
}
