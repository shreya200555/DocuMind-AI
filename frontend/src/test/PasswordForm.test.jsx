import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import PasswordForm from '../components/PasswordForm'

describe('PasswordForm', () => {
  it('renders password change fields', () => {
    render(<PasswordForm />)
    expect(screen.getByLabelText('Current password')).toBeInTheDocument()
    expect(screen.getByLabelText('New password')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Change password' })).toBeInTheDocument()
  })
})
