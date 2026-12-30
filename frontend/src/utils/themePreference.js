export const THEME_STORAGE_KEY = 'documind_theme'

export function getThemePreference(storage = localStorage) {
  return storage.getItem(THEME_STORAGE_KEY) === 'dark' ? 'dark' : 'light'
}

export function setThemePreference(theme, storage = localStorage) {
  const normalized = theme === 'dark' ? 'dark' : 'light'
  storage.setItem(THEME_STORAGE_KEY, normalized)
  document.documentElement.classList.toggle('dark', normalized === 'dark')
  return normalized
}
