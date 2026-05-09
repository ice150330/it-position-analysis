import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useThemeStore } from '@/stores/theme'

export interface EChartsTheme {
  color: string[]
  backgroundColor: string
  textStyle: { color: string }
  title: { textStyle: { color: string } }
  legend: { textStyle: { color: string } }
  tooltip: {
    backgroundColor: string
    borderColor: string
    textStyle: { color: string }
  }
  grid: { borderColor: string }
  xAxis: {
    axisLine: { lineStyle: { color: string } }
    axisLabel: { color: string }
    splitLine: { lineStyle: { color: string } }
  }
  yAxis: {
    axisLine: { lineStyle: { color: string } }
    axisLabel: { color: string }
    splitLine: { lineStyle: { color: string } }
  }
}

function readVar(name: string): string {
  const root = getComputedStyle(document.documentElement)
  return root.getPropertyValue(name).trim()
}

function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '')
  const bigint = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16)
  return [(bigint >> 16) & 255, (bigint >> 8) & 255, bigint & 255]
}

function paletteFromPrimary(primary: string): string[] {
  const [r, g, b] = hexToRgb(primary)
  return [
    `rgba(${r},${g},${b},1)`,
    `rgba(${r},${g},${b},0.8)`,
    `rgba(${r},${g},${b},0.6)`,
    `rgba(${r},${g},${b},0.4)`,
    `rgba(${r},${g},${b},0.3)`,
    `rgba(${r},${g},${b},0.2)`,
    `rgba(${r},${g},${b},0)`,
  ]
}

export function useEchartsTheme() {
  const route = useRoute()
  const themeStore = useThemeStore()
  const theme = ref<EChartsTheme>(buildTheme())

  function buildTheme(): EChartsTheme {
    const primary = readVar('--t-primary') || '#4F46E5'
    const textPrimary = readVar('--text-primary') || '#1E293B'
    const textSecondary = readVar('--text-secondary') || '#475569'
    const textTertiary = readVar('--text-tertiary') || '#94A3B8'
    const chartGrid = readVar('--chart-grid') || 'rgba(203,213,225,0.4)'
    const tooltipBg = readVar('--chart-tooltip-bg') || 'rgba(255,255,255,0.9)'
    const tooltipBorder = readVar('--chart-tooltip-border') || 'rgba(203,213,225,0.6)'
    const tooltipText = readVar('--chart-tooltip-text') || '#1E293B'

    return {
      color: paletteFromPrimary(primary),
      backgroundColor: 'transparent',
      textStyle: { color: textPrimary },
      title: { textStyle: { color: textPrimary } },
      legend: { textStyle: { color: textSecondary } },
      tooltip: {
        backgroundColor: tooltipBg,
        borderColor: tooltipBorder,
        textStyle: { color: tooltipText },
      },
      grid: { borderColor: chartGrid },
      xAxis: {
        axisLine: { lineStyle: { color: chartGrid } },
        axisLabel: { color: textTertiary },
        splitLine: { lineStyle: { color: chartGrid } },
      },
      yAxis: {
        axisLine: { lineStyle: { color: chartGrid } },
        axisLabel: { color: textTertiary },
        splitLine: { lineStyle: { color: chartGrid } },
      },
    }
  }

  watch(
    () => route.path,
    () => {
      requestAnimationFrame(() => {
        theme.value = buildTheme()
      })
    },
    { immediate: false }
  )

  watch(
    () => themeStore.colorMode,
    () => {
      requestAnimationFrame(() => { theme.value = buildTheme() })
    }
  )

  return { theme }
}
