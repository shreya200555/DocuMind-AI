import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import ProfileForm from '../components/ProfileForm'

describe('ProfileForm', () => {
  it('renders profile name controls', () => {
    render(<ProfileForm />)
    expect(screen.getByRole('textbox', { name: 'Display name' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Save profile' })).toBeInTheDocument()
  })
})
