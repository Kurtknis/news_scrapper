const API_BASE = 'http://localhost:5000'

function downloadFile(url, filename) {
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

export default function ExportButton({ hasArticles, disabled }) {
  const handleExport = async (format) => {
    if (!hasArticles) return
    try {
      const endpoint = format === 'pdf' ? '/api/export/pdf' : '/api/export/excel'
      const res = await fetch(`${API_BASE}${endpoint}`)
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        alert(err.error || 'Export gagal.')
        return
      }
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      downloadFile(url, format === 'pdf' ? 'news_articles.pdf' : 'news_articles.xlsx')
    } catch (e) {
      alert('Export gagal: ' + (e.message || 'Network error'))
    }
  }

  return (
    <div className="flex gap-2 flex-wrap">
      <button
        type="button"
        onClick={() => handleExport('pdf')}
        disabled={disabled || !hasArticles}
        className="px-4 py-2 rounded-lg bg-zinc-700 hover:bg-zinc-600 disabled:bg-zinc-800 disabled:text-zinc-500 disabled:cursor-not-allowed text-zinc-200 text-sm font-medium transition-colors"
      >
        Export PDF
      </button>
      <button
        type="button"
        onClick={() => handleExport('excel')}
        disabled={disabled || !hasArticles}
        className="px-4 py-2 rounded-lg bg-zinc-700 hover:bg-zinc-600 disabled:bg-zinc-800 disabled:text-zinc-500 disabled:cursor-not-allowed text-zinc-200 text-sm font-medium transition-colors"
      >
        Export Excel
      </button>
    </div>
  )
}
