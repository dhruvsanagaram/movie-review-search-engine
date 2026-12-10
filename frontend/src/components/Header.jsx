export default function Header() {
  return (
    <header className="bg-navy text-cream">
      <div className="mx-auto flex max-w-3xl flex-col gap-4 px-5 py-7 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-[0.72rem] font-semibold uppercase tracking-[0.22em] text-[#d7b899]">
            CS410 · Information Retrieval
          </p>

          <h1 className="mt-2 font-display text-[2.15rem] leading-none font-medium tracking-tight">
            Movie Review Search
          </h1>
        </div>

        <p className="max-w-xs text-sm leading-relaxed text-cream/75 sm:text-right">
          Rank critic writing with BM25 or a keyword baseline.
        </p>
      </div>

      <div className="h-1 bg-brown" />
    </header>
  )
}
