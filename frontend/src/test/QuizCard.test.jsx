import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import QuizCard from '../components/QuizCard'

describe('QuizCard', () => {
  const quiz = { id: 'quiz-1', title: 'Physics review', difficulty: 'medium', question_count: 12 }

  it('renders quiz metadata', () => {
    render(<QuizCard quiz={quiz} />)
    expect(screen.getByText('Physics review')).toBeInTheDocument()
    expect(screen.getByText(/medium · 12 questions/i)).toBeInTheDocument()
  })

  it('supports open and delete actions', () => {
    const onOpen = vi.fn()
    const onDelete = vi.fn()
    render(<QuizCard quiz={quiz} onOpen={onOpen} onDelete={onDelete} />)

    fireEvent.click(screen.getByRole('button', { name: 'Open quiz' }))
    fireEvent.click(screen.getByRole('button', { name: 'Delete Physics review' }))
    expect(onOpen).toHaveBeenCalledWith('quiz-1')
    expect(onDelete).toHaveBeenCalledWith('quiz-1')
  })
})
