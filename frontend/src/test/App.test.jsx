import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import App from '../App'

describe('landing experience', () => {
  beforeEach(() => {
    window.localStorage.clear()
    window.history.pushState({}, '', '/')
  })

  it('renders the DocuMind product introduction', () => {
    render(<App />)

    expect(screen.getByText(/Your documents,/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Start for free/i })).toBeInTheDocument()
  })

  it('provides skip navigation in the authenticated workspace', () => {
    window.localStorage.setItem('documind_token', 'test-token')
    window.history.pushState({}, '', '/dashboard')
    render(<App />)

    expect(screen.getByRole('link', { name: 'Skip to main content' })).toBeInTheDocument()
  })
})
