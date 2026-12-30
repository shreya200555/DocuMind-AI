import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import AccountDeletion from '../components/AccountDeletion'

describe('AccountDeletion', () => {
  it('requires a confirmation step', () => {
    render(<MemoryRouter><AccountDeletion /></MemoryRouter>)
    fireEvent.click(screen.getByRole('button', { name: 'Delete account' }))
    expect(screen.getByText(/permanently removes/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Delete account permanently' })).toBeInTheDocument()
  })
})
