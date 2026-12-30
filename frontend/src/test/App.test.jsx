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
})
