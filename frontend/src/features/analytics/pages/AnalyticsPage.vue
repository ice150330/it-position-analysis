<script setup lang="ts">
import { ref, computed, provide } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import TabBar from '@/shared/ui/tab/TabBar.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  MapPin, DollarSign, GraduationCap, Code2,
  BarChart3, PieChart, Activity, Download,
} from 'lucide-vue-next'
import { getCitySalary, getExpSalary, getSalaryDistribution, getTechTrends } from '@/shared/api'
import type { CitySalary, ExpSalary, SalaryDistribution, TechTrend } from '@/shared/types'

use([CanvasRenderer, BarChart, LineChart, GridComponent, TooltipComponent, LegendComponent])

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '多维分析'),
  subtitle: computed(() => '城市排行 · 薪资分布 · 经验趋势 · 技术热度'),
})

const { theme } = useEchartsTheme()

const cityData = ref<CitySalary[]>([])
const expData = ref<ExpSalary[]>([])
const salaryDist = ref<SalaryDistribution[]>([])
const techData = ref<TechTrend[]>([])
const loading = ref(true)
const activeTab = ref('city')

async function loadData() {
  try {
    const [city, exp, salary, tech] = await Promise.all([
      getCitySalary(15),
      getExpSalary(),
      getSalaryDistribution(),
      getTechTrends(15),
    ])
    cityData.value = (city as { data: { cities: CitySalary[] } }).data.cities
    expData.value = (exp as { data: { exp_levels: ExpSalary[] } }).data.exp_levels
    salaryDist.value = (salary as { data: { bins: SalaryDistribution[] } }).data.bins
    techData.value = (tech as { data: { keywords: TechTrend[] } }).data.keywords
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

loadData()

function makeTooltip() {
  return {
    trigger: 'axis' as const,
    backgroundColor: 'var(--chart-tooltip-bg)',
    borderColor: 'var(--chart-tooltip-border)',
    textStyle: { color: 'var(--chart-tooltip-text)' },
  }
}

const cityOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 100, right: 40, top: 30, bottom: 30 },
  xAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v / 1000).toFixed(0)}k` },
  },
  yAxis: {
    type: 'category' as const,
    data: cityData.value.map(d => d.city).reverse(),
    axisLine: { show: false },
    axisLabel: { color: 'var(--text-secondary)', fontSize: 13 },
  },
  series: [{
    type: 'bar' as const,
    data: cityData.value.map(d => d.avg_salary).reverse(),
    itemStyle: {
      borderRadius: [0, 8, 8, 0],
      color: {
        type: 'linear' as const, x: 0, y: 0, x2: 1, y2: 0,
        colorStops: [
          { offset: 0, color: theme.value.color[2] },
          { offset: 1, color: theme.value.color[0] },
        ],
      },
    },
    barWidth: 18,
    label: { show: true, position: 'right' as const, color: 'var(--text-tertiary)', formatter: (p: { value: number }) => `¥${(p.value / 1000).toFixed(1)}k` },
  }],
  tooltip: makeTooltip(),
}))

const salaryOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 60, right: 30, top: 30, bottom: 40 },
  xAxis: {
    type: 'category' as const,
    data: salaryDist.value.map(d => d.range),
    axisLine: { lineStyle: { color: 'var(--border-light)' } },
    axisLabel: { color: 'var(--text-tertiary)', rotate: 30 },
  },
  yAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)' },
  },
  series: [{
    type: 'bar' as const,
    data: salaryDist.value.map(d => d.count),
    itemStyle: {
      borderRadius: [8, 8, 0, 0],
      color: {
        type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [
          { offset: 0, color: theme.value.color[1] },
          { offset: 1, color: theme.value.color[5] },
        ],
      },
    },
    barWidth: '60%',
  }],
  tooltip: makeTooltip(),
}))

const expOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 80, right: 40, top: 30, bottom: 30 },
  xAxis: {
    type: 'category' as const,
    data: expData.value.map(d => d.exp),
    axisLine: { lineStyle: { color: 'var(--border-light)' } },
    axisLabel: { color: 'var(--text-secondary)' },
  },
  yAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v / 1000).toFixed(0)}k` },
  },
  series: [{
    type: 'line' as const,
    data: expData.value.map(d => d.avg_salary),
    smooth: true,
    symbol: 'circle',
    symbolSize: 10,
    lineStyle: { color: theme.value.color[0], width: 3 },
    itemStyle: { color: theme.value.color[0], borderColor: '#fff', borderWidth: 2 },
    areaStyle: {
      color: {
        type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [
          { offset: 0, color: theme.value.color[4] },
          { offset: 1, color: theme.value.color[6] },
        ],
      },
    },
  }],
  tooltip: makeTooltip(),
}))

const techOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 30, right: 30, top: 30, bottom: 50 },
  xAxis: {
    type: 'category' as const,
    data: techData.value.map(d => d.keyword),
    axisLine: { lineStyle: { color: 'var(--border-light)' } },
    axisLabel: { color: 'var(--text-tertiary)', rotate: 35 },
  },
  yAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)' },
  },
  series: [{
    type: 'bar' as const,
    data: techData.value.map((d, i) => ({
      value: d.count,
      itemStyle: {
        color: (i % 2 === 0) ? theme.value.color[0] : theme.value.color[1],
        borderRadius: [4, 4, 0, 0],
      },
    })),
    barWidth: '50%',
  }],
  tooltip: makeTooltip(),
}))

function exportCSV() {
  alert('导出功能即将上线')
}

const tabs = [
  { key: 'city', label: '城市分析', icon: MapPin },
  { key: 'salary', label: '薪资分布', icon: DollarSign },
  { key: 'experience', label: '经验趋势', icon: GraduationCap },
  { key: 'tech', label: '技术热度', icon: Code2 },
]

const chartMap: Record<string, { option: any; height: number }> = {
  city: { option: cityOption, height: 480 },
  salary: { option: salaryOption, height: 440 },
  experience: { option: expOption, height: 440 },
  tech: { option: techOption, height: 460 },
}

const summaries = [
  { label: '覆盖城市', value: () => cityData.value.length, icon: BarChart3, accent: 'primary' },
  { label: '技术标签', value: () => techData.value.length, icon: PieChart, accent: 'accent1' },
  { label: '薪资区间', value: () => salaryDist.value.length, icon: Activity, accent: 'accent2' },
  { label: '经验层级', value: () => expData.value.length, icon: GraduationCap, accent: 'accent3' },
]

function accentStyle(accent: string) {
  if (accent === 'primary') return {}
  const colorVar = accent === 'accent1' ? '--t-accent-1' : accent === 'accent2' ? '--t-accent-2' : '--t-accent-3'
  return {
    color: `var(${colorVar})`,
    strokeWidth: '2',
    filter: `drop-shadow(0 2px 6px rgba(var(--t-primary-rgb), 0.3))`,
  }
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-end">
      <GlassButton variant="secondary" size="sm" @click="exportCSV">
        <Download class="w-4 h-4 mr-1.5" stroke-width="2" />
        导出数据
      </GlassButton>
    </div>

    <!-- Summary -->
    <div class="grid grid-cols-4 gap-5">
      <GlassCard v-for="s in summaries" :key="s.label" class="p-5" kpi>
        <div class="flex items-center gap-4">
          <component :is="s.icon" class="w-6 h-6" :class="s.accent === 'primary' ? 'card-icon-glow' : ''" :style="s.accent !== 'primary' ? accentStyle(s.accent) : {}" stroke-width="2" />
          <div>
            <div class="text-[22px] font-bold tabular-nums text-theme-dark">{{ s.value() }}</div>
            <div class="text-sm text-tertiary-text">{{ s.label }}</div>
          </div>
        </div>
      </GlassCard>
    </div>

    <!-- Chart -->
    <GlassCard class="p-6">
      <div class="flex items-center gap-2 mb-4">
        <BarChart3 class="w-6 h-6 card-icon-glow" />
        <h3 class="text-base font-bold text-theme-dark">数据可视化</h3>
      </div>
      <TabBar :tabs="tabs" v-model:active="activeTab" />
      <div class="mt-5">
        <div v-if="loading" class="flex items-center justify-center text-tertiary-text text-base" :style="{ height: chartMap[activeTab].height + 'px' }">
          加载中...
        </div>
        <VChart
          v-else
          :option="chartMap[activeTab].option.value"
          :theme="theme"
          autoresize
          :style="{ height: chartMap[activeTab].height + 'px' }"
        />
      </div>
    </GlassCard>
  </div>
</template>
