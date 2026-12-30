import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import DocumentCard from '../components/DocumentCard'

describe('DocumentCard', () => {
  const document = {
    id: 'doc-1',
    name: 'Physics.pdf',
    file_type: 'pdf',
    status: 'ready',
    page_count: 12,
    size_bytes: 2048,
  }

  it('renders document metadata', () => {
    render(<DocumentCard document={document} />)

    expect(screen.getByText('Physics.pdf')).toBeInTheDocument()
    expect(screen.getByText('PDF')).toBeInTheDocument()
    expect(screen.getByText('12 pages')).toBeInTheDocument()
  })

  it('calls delete with the document id', () => {
    const onDelete = vi.fn()
    render(<DocumentCard document={document} onDelete={onDelete} />)

    fireEvent.click(screen.getByRole('button', { name: 'Delete Physics.pdf' }))
    expect(onDelete).toHaveBeenCalledWith('doc-1')
  })

  it('opens document preview', () => {
    const onPreview = vi.fn()
    render(<DocumentCard document={document} onPreview={onPreview} />)

    fireEvent.click(screen.getByRole('button', { name: 'Preview document' }))
    expect(onPreview).toHaveBeenCalledWith('doc-1')
  })
})
