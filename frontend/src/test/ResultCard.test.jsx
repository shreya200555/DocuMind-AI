import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import ResultCard from '../components/ResultCard'

describe('ResultCard', () => {
  it('renders result items', () => {
    render(<ResultCard title="Missing skills" items={['Docker', 'Kubernetes']} />)
    expect(screen.getByText('Missing skills')).toBeInTheDocument()
    expect(screen.getByText('Docker')).toBeInTheDocument()
  })

  it('renders an empty state', () => {
    render(<ResultCard title="Contradictions" items={[]} />)
    expect(screen.getByText('No items identified.')).toBeInTheDocument()
  })
})
