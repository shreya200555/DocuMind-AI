import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import LoadingSkeleton from '../components/LoadingSkeleton'

describe('LoadingSkeleton', () => {
  it('exposes an accessible loading status', () => {
    render(<LoadingSkeleton lines={3} />)
    expect(screen.getByRole('status', { name: 'Loading' })).toBeInTheDocument()
  })
})
