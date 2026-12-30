import { useEffect, useState } from 'react'
import { FileText, X } from 'lucide-react'
import { api } from '../api'

export default function DocumentPreview({ documentId, onClose }) {
  const [preview, setPreview] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!documentId) return
    setPreview(null)
    setError('')
    api(`/api/documents/${documentId}/preview?limit=4000`)
      .then(setPreview)
      .catch(err => setError(err.message))
  }, [documentId])

  if (!documentId) return null
  return (
    <aside className="fixed inset-y-0 right-0 z-[60] w-full max-w-md border-l border-black/[0.07] bg-ivory p-5 shadow-soft dark:border-white/10 dark:bg-[#1C1B21]" aria-label="Document preview">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2"><span className="grid h-9 w-9 place-items-center rounded-xl bg-lavenderSoft text-lavender"><FileText size={17} /></span><h2 className="text-sm font-bold">Document preview</h2></div>
        <button className="icon-button" onClick={onClose} aria-label="Close document preview"><X size={17} /></button>
      </div>
      {error && <p className="mt-5 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}
      {!preview && !error && <p className="mt-8 text-sm text-muted">Loading preview…</p>}
      {preview && (
        <div className="mt-6">
          <h3 className="truncate text-lg font-bold">{preview.name}</h3>
          <p className="mt-1 text-xs text-muted">{preview.file_type.toUpperCase()} · {preview.page_count ? `${preview.page_count} pages` : `${preview.chunk_count} chunks`}</p>
          <div className="mt-5 max-h-[calc(100vh-180px)] overflow-y-auto rounded-2xl border border-black/[0.06] bg-white p-4 text-sm leading-7 text-muted dark:border-white/10 dark:bg-white/5">
            {preview.preview || 'No extractable text.'}
          </div>
        </div>
      )}
    </aside>
  )
}
