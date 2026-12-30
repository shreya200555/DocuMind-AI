import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import CitationCard from '../components/CitationCard'

describe('CitationCard', () => {
  it('renders document and page metadata', () => {
    render(<CitationCard citation={{ document_name: 'Physics.pdf', page_number: 42, passage: 'Energy transfer details.' }} />)
    expect(screen.getByText('Physics.pdf · Page 42')).toBeInTheDocument()
  })

  it('reveals the supporting passage', () => {
    render(<CitationCard citation={{ document_name: 'Physics.pdf', page_number: null, passage: 'Energy transfer details.' }} />)
    fireEvent.click(screen.getByText('Physics.pdf'))
    expect(screen.getByText('Energy transfer details.')).toBeInTheDocument()
  })
})
