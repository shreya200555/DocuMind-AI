import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import Logo from '../components/Logo'

describe('Logo', () => {
  it('renders the DocuMind wordmark', () => {
    render(<Logo />)

    expect(screen.getByLabelText('DocuMind AI')).toBeInTheDocument()
    expect(screen.getByText(/DocuMind/i)).toBeInTheDocument()
  })

  it('supports compact rendering', () => {
    render(<Logo compact />)

    expect(screen.queryByText(/DocuMind/i)).not.toBeInTheDocument()
  })
})
