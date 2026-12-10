export default function MethodSelector({
  method,
  onMethodChange,
  disabled = false,
}) {
  const methods = [
    {
      value: 'bm25',
      label: 'BM25',
    },
    {
      value: 'keyword',
      label: 'Keyword',
    },
  ]

  return (
    <fieldset disabled={disabled} className="min-w-0">
      <legend className="mb-2 text-[0.72rem] font-semibold uppercase tracking-[0.16em] text-brown-deep">
        Ranking
      </legend>

      <div className="flex w-fit border border-line">
        {methods.map((option) => {
          const selected = method === option.value

          return (
            <label
              key={option.value}
              className={`cursor-pointer px-4 py-2 text-sm ${
                selected
                  ? 'bg-navy text-cream'
                  : 'bg-cream text-ink hover:bg-[#f6efe6]'
              }`}
            >
              <input
                type="radio"
                name="retrieval-method"
                value={option.value}
                checked={selected}
                onChange={() =>
                  onMethodChange(option.value)
                }
                className="sr-only"
              />
              {option.label}
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}
