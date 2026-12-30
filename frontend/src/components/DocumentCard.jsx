import { Trash2 } from 'lucide-react'

export default function DocumentCard({ document, onDelete }) {
  return (
    <article className="document-card">
      <div className="flex items-start justify-between">
        <span className={`file-icon ${document.file_type}`}>
          {document.file_type.toUpperCase()}
        </span>
        {onDelete && (
          <button
            className="icon-button"
            aria-label={`Delete ${document.name}`}
            onClick={() => onDelete(document.id)}
          >
            <Trash2 size={15} />
          </button>
        )}
      </div>
      <h3 className="mt-5 truncate text-sm font-bold">{document.name}</h3>
      <div className="mt-3 flex items-center justify-between text-[11px] text-muted">
        <span>{document.status}</span>
        <span>
          {document.page_count
            ? `${document.page_count} pages`
            : `${Math.max(1, Math.round(document.size_bytes / 1024))} KB`}
        </span>
      </div>
      {document.status === 'processing' && (
        <div className="mt-3 h-1 overflow-hidden rounded-full bg-black/5">
          <div className="h-full w-2/3 animate-pulse rounded-full bg-lavender" />
        </div>
      )}
    </article>
  )
}
