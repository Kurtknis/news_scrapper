import { useState } from 'react'
import SearchBar from './components/SearchBar'
import ArticleCard from './components/ArticleCard'
import ExportButton from './components/ExportButton'

const API_BASE = 'http://localhost:5000'

export default function App() {
  const [keyword, setKeyword] = useState('')
  const [articles, setArticles] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleScrape = async () => {
    if (!keyword.trim()) return
    setLoading(true)
    setError(null)
    setArticles([])
    try {
      const res = await fetch(`${API_BASE}/api/scrape`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword: keyword.trim(), max_articles: 5 }),
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.error || 'Gagal mengambil berita')
        return
      }
      setArticles(data.articles || [])
      if ((data.articles?.length ?? 0) === 0 && data.message) setError(data.message)
    } catch (e) {
      setError(e.message || 'Koneksi gagal. Pastikan backend di port 5000.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-zinc-900 text-zinc-200">
      <header className="border-b border-zinc-800 bg-zinc-900/95 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <h1 className="text-xl font-bold text-zinc-100">News Scraper</h1>
          <p className="text-sm text-zinc-500 mt-0.5">Cari & rangkum berita dari Detik & Kompas</p>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-8">
        <div className="flex flex-col items-center gap-6">
          <SearchBar keyword={keyword} setKeyword={setKeyword} onScrape={handleScrape} loading={loading} />

          {loading && (
            <div className="flex flex-col items-center gap-3 py-8">
              <div className="w-10 h-10 border-2 border-amber-500 border-t-transparent rounded-full animate-spin" />
              <p className="text-zinc-400 text-sm">Mengambil berita dan merangkum...</p>
            </div>
          )}

          {error && !loading && (
            <div className="w-full max-w-2xl rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 px-4 py-3 text-sm">
              {error}
            </div>
          )}

          {articles.length > 0 && !loading && (
            <>
              <div className="w-full flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <p className="text-zinc-400 text-sm">{articles.length} artikel ditemukan</p>
                <ExportButton hasArticles={articles.length > 0} disabled={loading} />
              </div>
              <ul className="w-full space-y-4">
                {articles.map((article, i) => (
                  <li key={i}>
                    <ArticleCard article={article} />
                  </li>
                ))}
              </ul>
            </>
          )}

          {!loading && articles.length === 0 && !error && keyword.trim() && (
            <p className="text-zinc-500 text-sm">Masukkan kata kunci lalu klik Scrape.</p>
          )}
        </div>
      </main>
    </div>
  )
}
