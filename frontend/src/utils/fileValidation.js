export const MAX_DOCUMENT_SIZE_BYTES = 25 * 1024 * 1024
export const ALLOWED_DOCUMENT_EXTENSIONS = ['pdf', 'docx', 'txt']

export function validateDocumentFile(file) {
  if (!file?.name) return 'A document name is required.'
  const normalizedExtension = file.name.includes('.')
    ? file.name.split('.').pop().toLowerCase()
    : ''
  if (!ALLOWED_DOCUMENT_EXTENSIONS.includes(normalizedExtension)) {
    return 'Supported formats are PDF, DOCX, and TXT.'
  }
  if (file.size === 0) return 'The selected document is empty.'
  if (file.size > MAX_DOCUMENT_SIZE_BYTES) return 'Document exceeds the 25 MB upload limit.'
  return ''
}
