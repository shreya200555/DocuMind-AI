import { describe, expect, it } from 'vitest'
import { parseSseLine } from '../utils/sse'

describe('parseSseLine', () => {
  it('parses token events', () => {
    expect(parseSseLine('data: {"type":"token","text":"Hello"}'))
      .toEqual({ type: 'token', text: 'Hello' })
  })

  it('ignores non-data lines and invalid JSON', () => {
    expect(parseSseLine(': keepalive')).toBeNull()
    expect(parseSseLine('data: invalid')).toBeNull()
  })
})
