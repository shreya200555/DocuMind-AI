import { beforeEach, describe, expect, it, vi } from 'vitest'
import { getThemePreference, setThemePreference } from '../utils/themePreference'

describe('themePreference', () => {
  beforeEach(() => {
    document.documentElement.className = ''
  })

  it('defaults to light and reads stored dark preference', () => {
    const storage = { getItem: vi.fn(() => null) }
    expect(getThemePreference(storage)).toBe('light')
    storage.getItem.mockReturnValue('dark')
    expect(getThemePreference(storage)).toBe('dark')
  })

  it('persists and applies a normalized theme', () => {
    const storage = { setItem: vi.fn() }
    expect(setThemePreference('dark', storage)).toBe('dark')
    expect(storage.setItem).toHaveBeenCalledWith('documind_theme', 'dark')
    expect(document.documentElement.classList.contains('dark')).toBe(true)

    expect(setThemePreference('unexpected', storage)).toBe('light')
    expect(document.documentElement.classList.contains('dark')).toBe(false)
  })
})
