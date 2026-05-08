<script setup lang="ts">
import { ref, computed, watchEffect, provide } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import GlassCard from '@/components/GlassCard.vue'
import ChartCard from '@/components/ChartCard.vue'
import { useEchartsTheme } from '@/composables/useEchartsTheme'
import { useAppStore } from '@/stores/app'
import {
  Briefcase, DollarSign, Building2, MapPin,
  TrendingUp, Code2, Users,
} from 'lucide-vue-next'
import { getOverview, getCitySalary, getTechTrends, getJobs } from '@/services/api'
import type { OverviewData, CitySalary, TechTrend, Job } from '@/types'

use([CanvasRenderer, BarChart, GridComponent, TooltipComponent, LegendComponent])

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '市场概览'),
  subtitle: computed(() => '25,591 条招聘数据 · 实时薪资与城市洞察'),
})

const appStore = useAppStore()
const { theme } = useEchartsTheme()

const overview = ref<OverviewData | null>(null)
const cityData = ref<CitySalary[]>([])
const techData = ref<TechTrend[]>([])
const hotJobs = ref<Job[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

async function load() {
  loading.value = true
  error.value = null
  try {
    const [ov, city, tech, jobs] = await Promise.all([
      getOverview(),
      getCitySalary(10),
      getTechTrends(12),
      getJobs({ page_size: 8, sort_by: 'date_desc' }),
    ])
    overview.value = ov.data
    cityData.value = (city as { data: { cities: CitySalary[] } }).data.cities
    techData.value = (tech as { data: { keywords: TechTrend[] } }).data.keywords
    hotJobs.value = jobs.data?.jobs || []
    appStore.setKpi({
      totalJobs: ov.data.total_jobs,
      avgSalary: ov.data.avg_salary,
      cityCount: ov.data.city_count,
    })
  } catch (e: any) {
    error.value = e?.message || '加载失败'
  } finally {
    loading.value = false
  }
}

load()

const cityChartOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 80, right: 24, top: 16, bottom: 16 },
  xAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    axisTick: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v / 1000).toFixed(0)}k` },
  },
  yAxis: {
    type: 'category' as const,
    data: cityData.value.map(d => d.city).reverse(),
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: { color: 'var(--text-secondary)' },
  },
  series: [{
    type: 'bar' as const,
    data: cityData.value.map(d => d.avg_salary).reverse(),
    itemStyle: {
      borderRadius: [0, 6, 6, 0],
      color: {
        type: 'linear' as const,
        x: 0, y: 0, x2: 1, y2: 0,
        colorStops: [
          { offset: 0, color: theme.value.color[2] },
          { offset: 1, color: theme.value.color[0] },
        ],
      },
    },
    barWidth: 16,
    label: {
      show: true,
      position: 'right' as const,
      color: 'var(--text-tertiary)',
      formatter: (p: any) => `¥${(p.value / 1000).toFixed(1)}k`,
    },
  }],
  tooltip: {
    trigger: 'axis' as const,
    backgroundColor: 'var(--chart-tooltip-bg)',
    borderColor: 'var(--chart-tooltip-border)',
    textStyle: { color: 'var(--chart-tooltip-text)' },
  },
}))

const techChartOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: { left: 16, right: 16, top: 16, bottom: 40 },
  xAxis: {
    type: 'category' as const,
    data: techData.value.map(d => d.keyword),
    axisLine: { lineStyle: { color: 'var(--border-light)' } },
    axisLabel: { color: 'var(--text-tertiary)', rotate: 30 },
    axisTick: { show: false },
  },
  yAxis: {
    type: 'value' as const,
    axisLine: { show: false },
    axisTick: { show: false },
    splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
    axisLabel: { color: 'var(--text-tertiary)' },
  },
  series: [{
    type: 'bar' as const,
    data: techData.value.map((d, i) => ({
      value: d.count,
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: (i % 2 === 0) ? theme.value.color[0] : theme.value.color[1],
      },
    })),
    barWidth: '50%',
  }],
  tooltip: {
    trigger: 'axis' as const,
    backgroundColor: 'var(--chart-tooltip-bg)',
    borderColor: 'var(--chart-tooltip-border)',
    textStyle: { color: 'var(--chart-tooltip-text)' },
  },
}))

const kpis = [
  { label: '总职位数', value: () => overview.value?.total_jobs || 0, suffix: '条', icon: Briefcase },
  { label: '平均薪资', value: () => Math.round(overview.value?.avg_salary || 0), prefix: '¥', suffix: '', icon: DollarSign },
  { label: '入驻公司', value: () => overview.value?.total_companies || 0, suffix: '家', icon: Building2 },
  { label: '热门城市', value: () => overview.value?.city_count || 0, suffix: '个', icon: MapPin },
]

watchEffect(() => {
  if (overview.value) {
    appStore.setKpi({
      totalJobs: overview.value.total_jobs,
      avgSalary: overview.value.avg_salary,
      cityCount: overview.value.city_count,
    })
  }
})
</script>

<template>
  <div class="space-y-6">
    <!-- Error Banner -->
    <div v-if="error" class="glass bg-red-50/80 border-red-200 text-red-700 px-6 py-4 rounded-2xl flex items-center justify-between">
      <span class="font-medium">加载失败: {{ error }}</span>
      <button class="text-sm font-semibold underline px-3 py-1 rounded-lg hover:bg-red-100 transition-colors" @click="load">重试</button>
    </div>

    <!-- KPI Cards -->
    <section class="grid grid-cols-4 gap-5">
      <GlassCard v-for="kpi in kpis" :key="kpi.label" class="p-5" kpi>
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-2xl flex items-center justify-center card-icon-gradient">
            <component :is="kpi.icon" class="w-7 h-7 text-white" stroke-width="2" />
          </div>
          <div>
            <div class="text-sm text-tertiary-text font-medium">{{ kpi.label }}</div>
            <div class="text-[22px] font-bold tabular-nums text-theme-dark mt-0.5">
              <span v-if="kpi.prefix">{{ kpi.prefix }}</span>
              {{ kpi.value().toLocaleString() }}
              <span v-if="kpi.suffix" class="text-sm font-normal text-tertiary-text">{{ kpi.suffix }}</span>
            </div>
          </div>
        </div>
      </GlassCard>
    </section>

    <!-- Charts Row -->
    <section class="grid grid-cols-2 gap-5">
      <ChartCard title="城市薪资排行 TOP10" :icon="TrendingUp">
        <div class="h-[340px]">
          <VChart v-if="!loading" :option="cityChartOption" :theme="theme" autoresize />
          <div v-else class="h-full flex items-center justify-center text-tertiary-text text-sm">加载中...</div>
        </div>
      </ChartCard>

      <ChartCard title="技术热度排行" :icon="Code2">
        <div class="h-[340px]">
          <VChart v-if="!loading" :option="techChartOption" :theme="theme" autoresize />
          <div v-else class="h-full flex items-center justify-center text-tertiary-text text-sm">加载中...</div>
        </div>
      </ChartCard>
    </section>

    <!-- Hot Jobs -->
    <GlassCard class="p-5">
      <div class="flex items-center gap-2 mb-4">
        <Users class="w-6 h-6 card-icon-glow" />
        <h3 class="text-base font-bold text-theme-dark">最新热门职位</h3>
      </div>
      <div class="space-y-2">
        <template v-if="loading">
          <div v-for="i in 5" :key="i" class="h-12 bg-theme-soft/50 rounded-xl animate-pulse" />
        </template>
        <div
          v-for="(job, idx) in hotJobs"
          :key="idx"
          class="flex items-center justify-between px-4 py-3 rounded-xl hover:bg-theme-soft/60 transition-colors"
        >
          <div class="flex items-center gap-4">
            <span class="text-base font-semibold text-primary-text">{{ job.job_name }}</span>
            <span class="text-sm text-tertiary-text">{{ job.company_name }}</span>
          </div>
          <div class="flex items-center gap-6">
            <span class="text-sm text-secondary-text">{{ job.area }}</span>
            <span class="text-sm font-semibold text-theme-primary tabular-nums">{{ job.salary_display }}</span>
          </div>
        </div>
      </div>
    </GlassCard>
  </div>
</template>
