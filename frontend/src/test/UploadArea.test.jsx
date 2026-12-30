import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import UploadArea from '../components/UploadArea'

describe('UploadArea', () => {
  it('renders the document dropzone and file chooser', () => {
    render(<UploadArea />)
    expect(screen.getByText('Drop documents here')).toBeInTheDocument()
    expect(screen.getByLabelText('Choose document files')).toBeInTheDocument()
  })

  it('shows validation feedback for unsupported files', () => {
    render(<UploadArea />)
    const file = new File(['image'], 'photo.png', { type: 'image/png' })
    fireEvent.change(screen.getByLabelText('Choose document files'), { target: { files: [file] } })
    expect(screen.getByText('Supported formats are PDF, DOCX, and TXT.')).toBeInTheDocument()
  })
})
