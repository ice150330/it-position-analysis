import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useThemeStore } from '@/stores/theme'

describe('theme store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('has default theme', () => {
    const store = useThemeStore()
    expect(store.currentTheme).toBe('indigo')
  })

  it('can set theme', () => {
    const store = useThemeStore()
    store.setTheme('teal')
    expect(store.currentTheme).toBe('teal')
  })

  it('can toggle color mode', () => {
    const store = useThemeStore()
    const initial = store.colorMode
    store.toggleColorMode()
    expect(store.colorMode).toBe(initial === 'light' ? 'dark' : 'light')
  })
})
