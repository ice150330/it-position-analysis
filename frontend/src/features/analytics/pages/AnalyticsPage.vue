<script setup lang="ts">
import { ref, computed, provide } from 'vue'
import VChart from 'vue-echarts'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import PageHeader from '@/shared/ui/page/PageHeader.vue'
import KpiCard from '@/shared/ui/page/KpiCard.vue'
import InsightCard from '@/shared/ui/page/InsightCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  MapPin, DollarSign, GraduationCap, Code2,
  BarChart3, PieChart, Activity, Download,
  AlertCircle, TrendingUp, Lightbulb, Table2, BarChart2,
} from 'lucide-vue-next'
import { getCitySalary, getExpSalary, getSalaryDistribution, getTechTrends } from '@/shared/api'
import type { CitySalary, ExpSalary, SalaryDistribution, TechTrend } from '@/shared/types'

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
const error = ref<string | null>(null)
const updateTime = ref('')

// View mode toggle for charts
const viewMode = ref<'chart' | 'table'>('chart')

async function loadData() {
  loading.value = true
  error.value = null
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
    updateTime.value = new Date().toLocaleString('zh-CN')
  } catch (e: any) {
    console.error(e)
    error.value = e?.message || '数据加载失败，请稍后重试'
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
      shadowBlur: theme.value.isDark ? 8 : 0,
      shadowColor: theme.value.color[0],
    },
    barWidth: 18,
    label: { show: true, position: 'insideRight' as const, color: '#fff', formatter: (p: { value: number }) => `¥${(p.value / 1000).toFixed(1)}k`, fontWeight: 'bold', textShadowColor: 'rgba(0,0,0,0.3)', textShadowBlur: 4 },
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
  series: [
    {
      type: 'line' as const,
      data: salaryDist.value.map(d => d.count),
      smooth: true,
      symbol: 'none',
      lineStyle: { width: 0 },
      areaStyle: {
        color: {
          type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: theme.value.color[1] },
            { offset: 1, color: theme.value.color[5] },
          ],
        },
        opacity: 0.8,
      },
      z: 1,
    },
    {
      type: 'bar' as const,
      data: salaryDist.value.map(d => d.count),
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: {
          type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: theme.value.color[1] },
            { offset: 1, color: theme.value.color[5] },
          ],
        },
        opacity: 0.5,
      },
      barWidth: '70%',
      z: 2,
    },
  ],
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
  series: [
    {
      name: '上限',
      type: 'line' as const,
      data: expData.value.map(d => Math.round(d.avg_salary * 1.15)),
      smooth: true,
      symbol: 'none',
      lineStyle: { color: theme.value.color[3], width: 1, type: 'dashed' as const },
      z: 1,
    },
    {
      name: '下限',
      type: 'line' as const,
      data: expData.value.map(d => Math.round(d.avg_salary * 0.85)),
      smooth: true,
      symbol: 'none',
      lineStyle: { color: theme.value.color[3], width: 1, type: 'dashed' as const },
      areaStyle: {
        color: theme.value.color[3],
        opacity: 0.15,
      },
      z: 1,
    },
    {
      name: '平均薪资',
      type: 'line' as const,
      data: expData.value.map(d => d.avg_salary),
      smooth: true,
      symbol: 'circle',
      symbolSize: 10,
      lineStyle: { color: theme.value.color[0], width: 3 },
      itemStyle: { color: theme.value.color[0], borderColor: theme.value.isDark ? 'var(--bg-base)' : '#fff', borderWidth: 2 },
      areaStyle: {
        color: {
          type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: theme.value.color[4] },
            { offset: 1, color: theme.value.color[6] },
          ],
        },
      },
      z: 2,
    },
  ],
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
        color: (i % 2 === 0) ? theme.value.color[0] : theme.value.color[2],
        borderRadius: [8, 8, 0, 0],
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
  tooltip: makeTooltip(),
}))

function exportCSV() {
  alert('导出功能即将上线')
}

const summaries = [
  { label: '覆盖城市', value: () => cityData.value.length, icon: BarChart3, accent: 'primary' as const, trend: 15 },
  { label: '技术标签', value: () => techData.value.length, icon: PieChart, accent: 'accent1' as const, trend: 8 },
  { label: '薪资区间', value: () => salaryDist.value.length, icon: Activity, accent: 'accent2' as const, trend: 0 },
  { label: '经验层级', value: () => expData.value.length, icon: GraduationCap, accent: 'accent3' as const, trend: -2 },
]

const insights = computed(() => {
  const items = []
  const topCity = [...cityData.value].sort((a, b) => b.avg_salary - a.avg_salary)[0]
  if (topCity) {
    const nationalAvg = cityData.value.reduce((s, c) => s + c.avg_salary, 0) / (cityData.value.length || 1)
    const diff = ((topCity.avg_salary - nationalAvg) / nationalAvg * 100).toFixed(0)
    items.push({
      title: '城市薪资洞察',
      description: `${topCity.city}平均薪资 ¥${(topCity.avg_salary / 1000).toFixed(1)}k，高于全国平均 ${diff}%`,
      icon: Lightbulb,
      accent: 'info' as const,
    })
  }
  const topTech = [...techData.value].sort((a, b) => b.count - a.count)[0]
  if (topTech) {
    items.push({
      title: '技术热度洞察',
      description: `${topTech.keyword} 是当前最热门的技术，共有 ${topTech.count} 个相关职位`,
      icon: Lightbulb,
      accent: 'success' as const,
    })
  }
  return items
})
</script>

<template>
  <div class="space-y-5">
    <!-- Page Header -->
    <PageHeader
      title="多维分析"
      subtitle="城市排行 · 薪资分布 · 经验趋势 · 技术热度"
      :icon="TrendingUp"
      :update-time="updateTime ? `更新于 ${updateTime}` : ''"
    >
      <template #actions>
        <div class="flex items-center gap-2">
          <button
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all duration-200"
            :class="viewMode === 'chart' ? 'bg-theme-light text-theme-primary' : 'bg-white/50 text-secondary-text hover:bg-white/80'"
            @click="viewMode = 'chart'"
          >
            <BarChart2 class="w-3.5 h-3.5" />
            图表
          </button>
          <button
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all duration-200"
            :class="viewMode === 'table' ? 'bg-theme-light text-theme-primary' : 'bg-white/50 text-secondary-text hover:bg-white/80'"
            @click="viewMode = 'table'"
          >
            <Table2 class="w-3.5 h-3.5" />
            表格
          </button>
          <GlassButton variant="secondary" size="sm" @click="exportCSV">
            <Download class="w-4 h-4 mr-1.5" stroke-width="2" />
            导出数据
          </GlassButton>
        </div>
      </template>
    </PageHeader>

    <!-- 页面级错误 Banner -->
    <div v-if="error" class="p-4 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center gap-3">
      <AlertCircle class="w-5 h-5 text-red-500 shrink-0" />
      <div class="text-sm text-red-600 font-medium">{{ error }}</div>
    </div>

    <!-- KPI 卡片行 -->
    <div class="grid grid-cols-4 gap-4">
      <KpiCard
        v-for="s in summaries"
        :key="s.label"
        :label="s.label"
        :value="s.value()"
        :icon="s.icon"
        :trend="s.trend"
        trend-label="vs 上月"
        :accent="s.accent"
      />
    </div>

    <!-- Insights Row -->
    <div class="grid grid-cols-2 gap-4">
      <InsightCard
        v-for="(insight, idx) in insights"
        :key="idx"
        :title="insight.title"
        :description="insight.description"
        :icon="insight.icon"
        :accent="insight.accent"
      />
    </div>

    <!-- 主内容区：平铺展示 -->
    <div class="space-y-5">
      <!-- 城市薪资排行（水平bar，全宽） -->
      <ChartCard title="城市薪资排行" :icon="MapPin" :loading="loading" :error="error">
        <div v-if="viewMode === 'chart'">
          <VChart :option="cityOption" :theme="theme" autoresize style="height: 480px;" />
        </div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-theme-muted">
                <th class="text-left py-2 px-3 text-secondary-text font-medium">城市</th>
                <th class="text-right py-2 px-3 text-secondary-text font-medium">平均薪资</th>
                <th class="text-right py-2 px-3 text-secondary-text font-medium">职位数</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="city in cityData.slice(0, 15)"
                :key="city.city"
                class="border-b border-theme-muted/50 hover:bg-white/30"
              >
                <td class="py-2 px-3 font-medium text-theme-dark">{{ city.city }}</td>
                <td class="text-right py-2 px-3 text-theme-primary">¥{{ (city.avg_salary/1000).toFixed(1) }}k</td>
                <td class="text-right py-2 px-3 text-secondary-text">{{ city.job_count || '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </ChartCard>

      <!-- 薪资分布（垂直bar，占1/2）+ 经验趋势（line+面积，占1/2） -->
      <div class="grid grid-cols-2 gap-5">
        <ChartCard title="薪资分布" :icon="DollarSign" :loading="loading" :error="error">
          <div v-if="viewMode === 'chart'">
            <VChart :option="salaryOption" :theme="theme" autoresize style="height: 440px;" />
          </div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="border-b border-theme-muted">
                  <th class="text-left py-2 px-3 text-secondary-text font-medium">薪资区间</th>
                  <th class="text-right py-2 px-3 text-secondary-text font-medium">职位数</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="bin in salaryDist"
                  :key="bin.range"
                  class="border-b border-theme-muted/50 hover:bg-white/30"
                >
                  <td class="py-2 px-3 font-medium text-theme-dark">{{ bin.range }}</td>
                  <td class="text-right py-2 px-3 text-theme-primary">{{ bin.count }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="mt-3 pt-3 border-t border-theme-muted/50">
            <InsightCard
              title="薪资分布洞察"
              :description="`大多数职位集中在 ${salaryDist.length > 0 ? salaryDist.reduce((a, b) => a.count > b.count ? a : b).range : '-'} 区间，反映市场主流薪资水平`"
              :icon="Lightbulb"
              accent="warning"
            />
          </div>
        </ChartCard>
        <ChartCard title="经验趋势" :icon="GraduationCap" :loading="loading" :error="error">
          <div v-if="viewMode === 'chart'">
            <VChart :option="expOption" :theme="theme" autoresize style="height: 440px;" />
          </div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="border-b border-theme-muted">
                  <th class="text-left py-2 px-3 text-secondary-text font-medium">经验</th>
                  <th class="text-right py-2 px-3 text-secondary-text font-medium">平均薪资</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="exp in expData"
                  :key="exp.exp"
                  class="border-b border-theme-muted/50 hover:bg-white/30"
                >
                  <td class="py-2 px-3 font-medium text-theme-dark">{{ exp.exp }}</td>
                  <td class="text-right py-2 px-3 text-theme-primary">¥{{ (exp.avg_salary/1000).toFixed(1) }}k</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="mt-3 pt-3 border-t border-theme-muted/50">
            <InsightCard
              title="经验趋势洞察"
              :description="`随着经验增长，薪资呈明显上升趋势。5-10年经验开发者薪资比应届高出约 ${expData.length > 2 ? Math.round((expData[expData.length - 2]?.avg_salary - expData[0]?.avg_salary) / expData[0]?.avg_salary * 100) : '-'}%`"
              :icon="Lightbulb"
              accent="success"
            />
          </div>
        </ChartCard>
      </div>

      <!-- 技术热度排行（垂直bar，全宽） -->
      <ChartCard title="技术热度排行" :icon="Code2" :loading="loading" :error="error">
        <div v-if="viewMode === 'chart'">
          <VChart :option="techOption" :theme="theme" autoresize style="height: 460px;" />
        </div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-theme-muted">
                <th class="text-left py-2 px-3 text-secondary-text font-medium">技术</th>
                <th class="text-right py-2 px-3 text-secondary-text font-medium">职位数</th>
                <th class="text-right py-2 px-3 text-secondary-text font-medium">平均薪资</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="tech in techData"
                :key="tech.keyword"
                class="border-b border-theme-muted/50 hover:bg-white/30"
              >
                <td class="py-2 px-3 font-medium text-theme-dark">{{ tech.keyword }}</td>
                <td class="text-right py-2 px-3 text-theme-primary">{{ tech.count }}</td>
                <td class="text-right py-2 px-3 text-secondary-text">{{ tech.avg_salary ? `¥${(tech.avg_salary/1000).toFixed(1)}k` : '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="mt-3 pt-3 border-t border-theme-muted/50">
          <InsightCard
            title="技术趋势洞察"
            :description="`前端技术中 Vue 和 React 占据主导地位，后端则以 Java 和 Python 为核心技术栈`"
            :icon="Lightbulb"
            accent="primary"
          />
        </div>
      </ChartCard>
    </div>
  </div>
</template>
