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

export const useAppStore = defineStore('app', () => {
  const currentTheme = ref('indigo')
  const colorMode = ref<'light' | 'dark'>(getInitialMode())
  const isLoading = ref(false)
  const kpiData = ref({
    totalJobs: 0,
    avgSalary: 0,
    cityCount: 0,
  })

  function setTheme(theme: string) {
    currentTheme.value = theme
  }

  function toggleColorMode() {
    colorMode.value = colorMode.value === 'light' ? 'dark' : 'light'
    try { localStorage.setItem(COLOR_MODE_KEY, colorMode.value) } catch {}
  }

  function setLoading(v: boolean) {
    isLoading.value = v
  }

  function setKpi(data: { totalJobs?: number; avgSalary?: number; cityCount?: number }) {
    kpiData.value = { ...kpiData.value, ...data }
  }

  return {
    currentTheme,
    colorMode,
    isLoading,
    kpiData,
    setTheme,
    toggleColorMode,
    setLoading,
    setKpi,
  }
})
