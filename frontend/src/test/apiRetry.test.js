import { describe, expect, it, vi } from 'vitest'
import { fetchWithRetry, shouldRetryStatus } from '../api'

describe('fetchWithRetry', () => {
  it('recognizes transient server statuses', () => {
    expect(shouldRetryStatus(502)).toBe(true)
    expect(shouldRetryStatus(503)).toBe(true)
    expect(shouldRetryStatus(400)).toBe(false)
  })

  it('retries transient failures then returns success', async () => {
    const fetchFunction = vi.fn()
      .mockResolvedValueOnce({ status: 503 })
      .mockResolvedValueOnce({ status: 200 })

    const response = await fetchWithRetry(fetchFunction, '/api/health', {}, 1)

    expect(response.status).toBe(200)
    expect(fetchFunction).toHaveBeenCalledTimes(2)
  })
})
