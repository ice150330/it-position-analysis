<script setup lang="ts">
import { ref, computed, watchEffect, provide } from 'vue'
import VChart from 'vue-echarts'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import PageHeader from '@/shared/ui/page/PageHeader.vue'
import KpiCard from '@/shared/ui/page/KpiCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import { useOverview } from '../composables/useOverview'
import {
  Briefcase, DollarSign, Building2, MapPin,
  TrendingUp, Code2, Users, Filter,
} from 'lucide-vue-next'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '市场概览'),
  subtitle: computed(() => '25,591 条招聘数据 · 实时薪资与城市洞察'),
})

const { theme } = useEchartsTheme()
const { overview, cityData, techData, hotJobs, loading, error, load } = useOverview()

load()

const updateTime = computed(() => {
  const now = new Date()
  return `数据更新于 ${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
})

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
      borderRadius: [0, 8, 8, 0],
      color: {
        type: 'linear' as const,
        x: 0, y: 0, x2: 1, y2: 0,
        colorStops: [
          { offset: 0, color: theme.value.color[1] },
          { offset: 1, color: theme.value.color[0] },
        ],
      },
      shadowBlur: theme.value.isDark ? 8 : 0,
      shadowColor: theme.value.color[0],
    },
    barWidth: 18,
    label: {
      show: true,
      position: 'insideRight' as const,
      color: '#fff',
      formatter: (p: any) => `¥${(p.value / 1000).toFixed(1)}k`,
      fontWeight: 'bold',
      textShadowColor: 'rgba(0,0,0,0.3)',
      textShadowBlur: 4,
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
        borderRadius: [8, 8, 0, 0],
        color: (i % 2 === 0) ? theme.value.color[0] : theme.value.color[2],
        shadowBlur: theme.value.isDark ? 10 : 0,
        shadowColor: theme.value.color[0],
      },
    })),
    barWidth: '50%',
    label: {
      show: true,
      position: 'top' as const,
      color: 'var(--text-tertiary)',
      fontSize: 11,
    },
  }],
  tooltip: {
    trigger: 'axis' as const,
    backgroundColor: 'var(--chart-tooltip-bg)',
    borderColor: 'var(--chart-tooltip-border)',
    textStyle: { color: 'var(--chart-tooltip-text)' },
  },
}))

const kpis = [
  { label: '总职位数', value: () => overview.value?.total_jobs || 0, suffix: '条', icon: Briefcase, trend: 12 },
  { label: '平均薪资', value: () => Math.round(overview.value?.avg_salary || 0), prefix: '¥', suffix: '', icon: DollarSign, trend: 8 },
  { label: '入驻公司', value: () => overview.value?.total_companies || 0, suffix: '家', icon: Building2, trend: 5 },
  { label: '热门城市', value: () => overview.value?.city_count || 0, suffix: '个', icon: MapPin, trend: -3 },
]

const rankBadgeClass = (idx: number) => {
  if (idx === 0) return 'bg-gradient-to-br from-amber-300 to-amber-500 text-white shadow-amber-200'
  if (idx === 1) return 'bg-gradient-to-br from-slate-300 to-slate-400 text-white shadow-slate-200'
  if (idx === 2) return 'bg-gradient-to-br from-orange-300 to-orange-400 text-white shadow-orange-200'
  return 'bg-theme-soft text-tertiary-text'
}

const topCities = ['北京', '上海', '深圳', '杭州', '广州', '成都']
const activeCityFilter = ref<string | null>(null)

const techTagCloud = computed(() => {
  return techData.value.slice(0, 15).map((d, i) => ({
    name: d.keyword,
    count: d.count,
    size: Math.max(0.75, 1.25 - i * 0.03),
    opacity: Math.max(0.6, 1 - i * 0.04),
  }))
})
</script>

<template>
  <div class="space-y-6">
    <!-- Error Banner -->
    <div v-if="error" class="glass bg-red-50/80 border-red-200 text-red-700 px-6 py-4 rounded-2xl flex items-center justify-between">
      <span class="font-medium">加载失败: {{ error }}</span>
      <button class="text-sm font-semibold underline px-3 py-1 rounded-lg hover:bg-red-100 transition-colors" @click="load">重试</button>
    </div>

    <!-- Page Header -->
    <PageHeader
      title="市场概览"
      subtitle="25,591 条招聘数据 · 实时薪资与城市洞察"
      :icon="TrendingUp"
      :update-time="updateTime"
    />

    <!-- KPI Cards -->
    <section class="grid grid-cols-4 gap-5">
      <KpiCard
        v-for="kpi in kpis"
        :key="kpi.label"
        :label="kpi.label"
        :value="kpi.value().toLocaleString()"
        :prefix="kpi.prefix"
        :suffix="kpi.suffix"
        :icon="kpi.icon"
        :trend="kpi.trend"
        trend-label="vs 上周"
      />
    </section>

    <!-- Quick Filter Tags -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-3">
        <Filter class="w-4 h-4 text-theme-primary" stroke-width="2" />
        <span class="text-sm font-medium text-theme-dark">快速筛选:</span>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="city in topCities"
            :key="city"
            class="px-3 py-1 rounded-lg text-xs font-medium transition-all duration-200"
            :class="activeCityFilter === city
              ? 'bg-theme-primary text-white shadow-md'
              : 'bg-theme-soft text-secondary-text hover:bg-theme-light hover:text-theme-primary'"
            @click="activeCityFilter = activeCityFilter === city ? null : city"
          >
            {{ city }}
          </button>
        </div>
      </div>
    </GlassCard>

    <!-- Charts Row -->
    <section class="grid grid-cols-2 gap-5">
      <ChartCard title="城市薪资排行 TOP10" :icon="TrendingUp" :loading="loading" :error="error">
        <div class="h-[340px]">
          <VChart :option="cityChartOption" :theme="theme" autoresize />
        </div>
      </ChartCard>

      <ChartCard title="技术热度排行" :icon="Code2" :loading="loading" :error="error">
        <div class="h-[340px]">
          <VChart :option="techChartOption" :theme="theme" autoresize />
        </div>
        <!-- Tech Tag Cloud -->
        <div class="mt-3 pt-3 border-t border-theme-muted/50">
          <div class="flex flex-wrap gap-2 items-center">
            <span class="text-xs text-tertiary-text mr-1">TOP 技术:</span>
            <span
              v-for="tag in techTagCloud"
              :key="tag.name"
              class="px-2.5 py-1 rounded-full text-xs font-medium bg-theme-soft text-theme-primary border border-theme-muted/40 transition-all duration-200 hover:bg-theme-light hover:scale-105 cursor-default"
              :style="{ fontSize: `${tag.size}rem`, opacity: tag.opacity }"
            >
              {{ tag.name }}
            </span>
          </div>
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
            <div
              class="w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
              :class="rankBadgeClass(idx)"
            >
              {{ idx + 1 }}
            </div>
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
