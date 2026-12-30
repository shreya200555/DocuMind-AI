import { FileText } from 'lucide-react'

export default function CitationCard({ citation }) {
  const label = `${citation.document_name}${citation.page_number ? ` · Page ${citation.page_number}` : ''}`
  return (
    <details className="citation">
      <summary>
        <FileText size={13} aria-hidden="true" />
        <span>{label}</span>
      </summary>
      <p>{citation.passage}</p>
    </details>
  )
}
