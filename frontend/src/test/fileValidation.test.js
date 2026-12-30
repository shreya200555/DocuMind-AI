import { describe, expect, it } from 'vitest'
import { MAX_DOCUMENT_SIZE_BYTES, validateDocumentFile } from '../utils/fileValidation'

describe('validateDocumentFile', () => {
  it('accepts supported document files', () => {
    expect(validateDocumentFile({ name: 'Notes.PDF', size: 1024 })).toBe('')
  })

  it('rejects unsupported extensions', () => {
    expect(validateDocumentFile({ name: 'image.png', size: 1024 }))
      .toBe('Supported formats are PDF, DOCX, and TXT.')
  })

  it('rejects empty and oversized files', () => {
    expect(validateDocumentFile({ name: 'empty.txt', size: 0 }))
      .toBe('The selected document is empty.')
    expect(validateDocumentFile({ name: 'large.pdf', size: MAX_DOCUMENT_SIZE_BYTES + 1 }))
      .toBe('Document exceeds the 25 MB upload limit.')
  })
})
