import { useRef, useState } from 'react'
import { Check, UploadCloud } from 'lucide-react'
import { validateDocumentFile } from '../utils/fileValidation'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function UploadArea({ compact = false, onUploaded }) {
  const input = useRef(null)
  const [drag, setDrag] = useState(false)
  const [uploads, setUploads] = useState([])

  function upload(file) {
    const validationError = validateDocumentFile(file)
    if (validationError) {
      setUploads(items => [...items, { name: file.name, progress: 0, error: validationError }])
      return
    }
    setUploads(items => [...items, { name: file.name, progress: 0 }])
    const form = new FormData()
    form.append('file', file)
    const request = new XMLHttpRequest()
    request.open('POST', `${API_URL}/api/documents/upload`)
    const token = localStorage.getItem('documind_token')
    if (token) request.setRequestHeader('Authorization', `Bearer ${token}`)
    request.upload.onprogress = event => {
      if (!event.lengthComputable) return
      const progress = Math.round((event.loaded / event.total) * 100)
      setUploads(items => items.map(item => item.name === file.name ? { ...item, progress } : item))
    }
    request.onload = () => {
      if (request.status >= 200 && request.status < 300) {
        setUploads(items => items.map(item => item.name === file.name ? { ...item, progress: 100, complete: true } : item))
        onUploaded?.()
      } else {
        let error = 'Upload failed.'
        try { error = JSON.parse(request.responseText).detail || error } catch {}
        setUploads(items => items.map(item => item.name === file.name ? { ...item, error } : item))
      }
    }
    request.onerror = () => {
      setUploads(items => items.map(item => item.name === file.name ? { ...item, error: 'Network error.' } : item))
    }
    request.send(form)
  }

  function handleFiles(files) {
    Array.from(files || []).forEach(upload)
  }

  return (
    <div>
      <div
        onDragOver={event => { event.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={event => { event.preventDefault(); setDrag(false); handleFiles(event.dataTransfer.files) }}
        className={`upload-area ${drag ? 'dragging' : ''} ${compact ? 'py-6' : 'py-10'}`}
      >
        <input ref={input} type="file" multiple accept=".pdf,.docx,.txt" aria-label="Choose document files" className="hidden" onChange={event => handleFiles(event.target.files)} />
        <button type="button" aria-label="Choose documents" className="grid h-12 w-12 place-items-center rounded-2xl bg-lavenderSoft text-lavender" onClick={() => input.current?.click()}>
          <UploadCloud size={21} />
        </button>
        <div className="ml-4 text-left">
          <p className="text-sm font-bold">Drop documents here</p>
          <p className="mt-1 text-xs text-muted">PDF, DOCX or TXT · up to 25 MB</p>
        </div>
      </div>
      {uploads.length > 0 && (
        <div className="mt-3 space-y-2">
          {uploads.map((item, index) => (
            <div key={`${item.name}-${index}`} className="rounded-xl border border-black/[0.06] bg-white px-3 py-2.5 dark:border-white/10 dark:bg-white/5">
              <div className="flex items-center justify-between gap-3 text-xs">
                <span className="truncate font-semibold">{item.name}</span>
                {item.complete ? <span className="flex items-center gap-1 text-lavender"><Check size={13} /> Complete</span> : <span className={item.error ? 'text-red-500' : 'text-muted'}>{item.error || `${item.progress}%`}</span>}
              </div>
              {!item.error && <div className="mt-2 h-1 overflow-hidden rounded-full bg-black/5"><div className="h-full rounded-full bg-lavender transition-all" style={{ width: `${item.progress}%` }} /></div>}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
