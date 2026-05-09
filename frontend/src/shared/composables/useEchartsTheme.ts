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
    extraCssText: string
    padding: number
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
  isDark: boolean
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

function paletteFromPrimary(primary: string, isDark: boolean): string[] {
  const [r, g, b] = hexToRgb(primary)
  if (isDark) {
    // Dark mode: slightly desaturated, higher opacity for visibility
    return [
      `rgba(${r},${g},${b},0.95)`,
      `rgba(${r},${g},${b},0.75)`,
      `rgba(${r},${g},${b},0.55)`,
      `rgba(${r},${g},${b},0.40)`,
      `rgba(${r},${g},${b},0.30)`,
      `rgba(${r},${g},${b},0.18)`,
      `rgba(${r},${g},${b},0.06)`,
    ]
  }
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
    const isDark = themeStore.colorMode === 'dark'
    const primary = readVar('--t-primary') || '#4F46E5'
    const textPrimary = readVar('--text-primary') || (isDark ? '#F1F5F9' : '#1E293B')
    const textSecondary = readVar('--text-secondary') || (isDark ? '#CBD5E1' : '#475569')
    const textTertiary = readVar('--text-tertiary') || (isDark ? '#64748B' : '#94A3B8')
    // Dark mode: lower grid opacity (0.1 instead of 0.2)
    const gridAlpha = isDark ? '0.10' : '0.25'
    const chartGrid = `rgba(148,163,184,${gridAlpha})`
    const tooltipBg = readVar('--chart-tooltip-bg') || (isDark ? 'rgba(15,23,42,0.95)' : 'rgba(255,255,255,0.95)')
    const tooltipBorder = readVar('--chart-tooltip-border') || (isDark ? 'rgba(71,85,105,0.6)' : 'rgba(203,213,225,0.7)')
    const tooltipText = readVar('--chart-tooltip-text') || (isDark ? '#F1F5F9' : '#0F172A')
    const shadowColor = isDark ? `rgba(${hexToRgb(primary).join(',')},0.4)` : 'rgba(15,23,42,0.15)'
    const tooltipShadow = isDark
      ? `0 8px 32px rgba(0,0,0,0.5), 0 0 0 1px rgba(255,255,255,0.06)`
      : `0 8px 32px rgba(15,23,42,0.12), 0 0 0 1px rgba(255,255,255,0.5)`

    return {
      color: paletteFromPrimary(primary, isDark),
      isDark,
      backgroundColor: 'transparent',
      textStyle: { color: textPrimary },
      title: { textStyle: { color: textPrimary } },
      legend: { textStyle: { color: textSecondary } },
      tooltip: {
        backgroundColor: tooltipBg,
        borderColor: tooltipBorder,
        textStyle: { color: tooltipText },
        extraCssText: `border-radius:12px;box-shadow:${tooltipShadow};backdrop-filter:blur(8px);`,
        padding: 12,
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
