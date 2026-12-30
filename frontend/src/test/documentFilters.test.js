import { describe, expect, it } from 'vitest'
import { buildDocumentQuery } from '../utils/documentFilters'

describe('buildDocumentQuery', () => {
  it('includes only active filters', () => {
    expect(buildDocumentQuery({ search: '  physics  ', fileType: 'pdf' }))
      .toBe('search=physics&file_type=pdf&sort_by=created_at&order=desc&limit=50&offset=0')
  })

  it('includes status and sorting parameters', () => {
    expect(buildDocumentQuery({ status: 'ready', sortBy: 'name', order: 'asc', limit: 20, offset: 40 }))
      .toBe('status=ready&sort_by=name&order=asc&limit=20&offset=40')
  })
})
