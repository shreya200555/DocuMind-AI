import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import SearchBox from '../components/SearchBox'

describe('SearchBox', () => {
  it('exposes an accessible search label', () => {
    render(<SearchBox value="" onChange={() => {}} label="Search documents" />)
    expect(screen.getByRole('searchbox', { name: 'Search documents' })).toBeInTheDocument()
  })

  it('reports entered search text', () => {
    const onChange = vi.fn()
    render(<SearchBox value="" onChange={onChange} />)

    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'physics' } })
    expect(onChange).toHaveBeenCalledWith('physics')
  })
})
