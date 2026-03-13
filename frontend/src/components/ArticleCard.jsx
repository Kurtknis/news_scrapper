import { useState } from 'react'

export default function ArticleCard({ article }) {
  const [expanded, setExpanded] = useState(false)
  const { title, url, published_date, summary, source } = article
  const shortSummary = summary?.length > 120 ? summary.slice(0, 120) + '...' : summary

  return (
    <article className="rounded-xl bg-zinc-800/80 border border-zinc-700 overflow-hidden hover:border-zinc-600 transition-colors">
      <div className="p-4 sm:p-5">
        <div className="flex items-start justify-between gap-2">
          <h3 className="text-lg font-semibold text-zinc-100 leading-tight flex-1">{title}</h3>
          {source && (
            <span className="shrink-0 text-xs uppercase tracking-wider text-amber-500/90 bg-amber-500/10 px-2 py-1 rounded">
              {source}
            </span>
          )}
        </div>
        <p className="mt-1 text-sm text-zinc-400">
          {published_date !== 'N/A' ? published_date : 'Tanggal tidak tersedia'}
        </p>
        <p className="mt-3 text-zinc-300 text-sm leading-relaxed">
          {expanded ? summary : shortSummary}
          {summary?.length > 120 && (
            <button
              type="button"
              onClick={() => setExpanded(!expanded)}
              className="ml-1 text-amber-400 hover:text-amber-300 text-sm font-medium"
            >
              {expanded ? ' Sembunyikan' : ' Selengkapnya'}
            </button>
          )}
        </p>
        {url && (
          <a
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 mt-3 text-sm text-amber-400 hover:text-amber-300"
          >
            Baca artikel asli →
          </a>
        )}
      </div>
    </article>
  )
}
