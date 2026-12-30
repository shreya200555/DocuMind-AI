export function buildDocumentQuery({ search = '', fileType = '', status = '', sortBy = 'created_at', order = 'desc', limit = 50, offset = 0 } = {}) {
  const params = new URLSearchParams()
  if (search.trim()) params.set('search', search.trim())
  if (fileType) params.set('file_type', fileType)
  if (status) params.set('status', status)
  params.set('sort_by', sortBy)
  params.set('order', order)
  params.set('limit', String(limit))
  params.set('offset', String(offset))
  return params.toString()
}
