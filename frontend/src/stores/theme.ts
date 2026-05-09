import { defineStore } from 'pinia'
import { ref } from 'vue'

const COLOR_MODE_KEY = 'app-color-mode'

function getInitialMode(): 'light' | 'dark' {
  try {
    const saved = localStorage.getItem(COLOR_MODE_KEY)
    if (saved === 'light' || saved === 'dark') return saved
  } catch {}
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export const useThemeStore = defineStore('theme', () => {
  const currentTheme = ref('indigo')
  const colorMode = ref<'light' | 'dark'>(getInitialMode())

  function setTheme(theme: string) {
    currentTheme.value = theme
  }

  function toggleColorMode() {
    colorMode.value = colorMode.value === 'light' ? 'dark' : 'light'
    try { localStorage.setItem(COLOR_MODE_KEY, colorMode.value) } catch {}
  }

  return {
    currentTheme,
    colorMode,
    setTheme,
    toggleColorMode,
  }
})
