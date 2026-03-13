export default function SearchBar({ keyword, setKeyword, onScrape, loading }) {
  return (
    <div className="flex flex-col sm:flex-row gap-3 w-full max-w-2xl">
      <input
        type="text"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && onScrape()}
        placeholder="Kata kunci berita (contoh: pilpres, ekonomi)..."
        className="flex-1 px-4 py-3 rounded-lg bg-zinc-800 border border-zinc-600 text-zinc-100 placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent"
        disabled={loading}
      />
      <button
        onClick={onScrape}
        disabled={loading || !keyword.trim()}
        className="px-6 py-3 rounded-lg bg-amber-500 hover:bg-amber-600 disabled:bg-zinc-600 disabled:cursor-not-allowed text-zinc-900 font-medium transition-colors"
      >
        {loading ? 'Memuat...' : 'Scrape'}
      </button>
    </div>
  )
}
