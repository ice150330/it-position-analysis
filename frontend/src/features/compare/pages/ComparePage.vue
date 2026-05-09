<script setup lang="ts">
import { ref, provide, computed, onMounted } from 'vue'
import VChart from 'vue-echarts'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import PageHeader from '@/shared/ui/page/PageHeader.vue'
import KpiCard from '@/shared/ui/page/KpiCard.vue'
import InsightCard from '@/shared/ui/page/InsightCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  MapPin, Code2, Building2, BarChart3,
  TrendingUp, AlertCircle, Download, Trophy,
  FileText, ArrowUpRight, ArrowDownRight,
} from 'lucide-vue-next'
import type { CityAnalytics, TechTrend, SkillCombination, CompanyItem } from '@/shared/types'
import { getCityAnalytics, getTechTrends, getSkillCombinations, getCompanies } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '多维对比'),
  subtitle: computed(() => '城市 · 技术 · 公司 · 并排分析'),
})

const { theme } = useEchartsTheme()

// 城市对比数据
const cityData = ref<CityAnalytics | null>(null)
const cityLoading = ref(false)
const cityError = ref<string | null>(null)
const selectedCities = ref(['北京', '上海', '深圳', '杭州'])

// 技术对比数据
const techTrends = ref<TechTrend[]>([])
const skillCombinations = ref<SkillCombination[]>([])
const techLoading = ref(false)
const techError = ref<string | null>(null)
const selectedTechs = ref(['Python', 'Java', 'Go', 'Vue'])

// 公司对比数据
const companies = ref<CompanyItem[]>([])
const companyLoading = ref(false)
const companyError = ref<string | null>(null)
const selectedCompanies = ref<string[]>([])

const pageError = ref<string | null>(null)
const updateTime = ref('')

// 城市对比柱状图
const cityCompareOption = computed(() => {
  if (!cityData.value) return {}
  const cities = selectedCities.value
  const cityItems = cityData.value.cities.filter(c => cities.includes(c.city))

  const series = cities.map((city, idx) => {
    const item = cityItems.find(c => c.city === city)
    const data = [
      item?.avg_salary || 0,
      item?.min_salary || 0,
      item?.max_salary || 0,
    ]
    return {
      name: city,
      type: 'bar' as const,
      data,
      itemStyle: {
        color: theme.value.color[idx % 7],
        borderRadius: [4, 4, 0, 0],
        shadowBlur: theme.value.isDark ? 8 : 0,
        shadowColor: theme.value.color[idx % 7],
      },
      barGap: '5%',
      markPoint: {
        data: [
          { type: 'max' as const, name: '最高' },
          { type: 'min' as const, name: '最低' },
        ],
        symbolSize: 36,
        label: {
          fontSize: 10,
          color: '#fff',
          formatter: (p: any) => `¥${(p.value/1000).toFixed(0)}k`,
        },
        itemStyle: {
          color: theme.value.color[(idx + 3) % 7],
        },
      },
    }
  })

  return {
    backgroundColor: 'transparent',
    legend: {
      data: cities,
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    grid: { left: 60, right: 30, top: 50, bottom: 40 },
    xAxis: {
      type: 'category' as const,
      data: ['平均薪资', '最低薪资', '最高薪资'],
      axisLabel: { color: theme.value.xAxis.axisLabel.color },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: {
        color: theme.value.yAxis.axisLabel.color,
        formatter: (v: number) => `¥${(v/1000).toFixed(0)}k`,
      },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    series,
    tooltip: {
      trigger: 'axis' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
      formatter: (params: any) => {
        let result = params[0].axisValue + '<br/>'
        params.forEach((p: any) => {
          result += `${p.marker} ${p.seriesName}: ¥${(p.value/1000).toFixed(1)}k<br/>`
        })
        return result
      },
    },
  }
})

// 技术雷达图配置（多维能力）
const techRadarOption = computed(() => {
  if (!techTrends.value.length) return {}
  const techs = selectedTechs.value
  const items = techTrends.value.filter(t => techs.includes(t.keyword))
  if (items.length === 0) return {}

  const maxCount = Math.max(...items.map(t => t.count), 1)
  const maxSalary = Math.max(...items.map(t => t.avg_salary || 0), 1)

  return {
    backgroundColor: 'transparent',
    legend: {
      data: items.map(t => t.keyword),
      textStyle: { color: theme.value.legend.textStyle.color },
      bottom: 0,
    },
    radar: {
      indicator: [
        { name: '职位数量', max: maxCount * 1.2 },
        { name: '平均薪资', max: maxSalary * 1.2 },
        { name: '增长趋势', max: 100 },
        { name: '市场需求', max: 100 },
        { name: '技术热度', max: 100 },
      ],
      axisName: { color: theme.value.legend.textStyle.color },
      splitArea: {
        areaStyle: {
          color: theme.value.isDark
            ? ['rgba(255,255,255,0.02)', 'rgba(255,255,255,0.04)']
            : ['rgba(0,0,0,0.02)', 'rgba(0,0,0,0.04)'],
        },
      },
    },
    series: [{
      type: 'radar' as const,
      data: items.map((t, idx) => ({
        name: t.keyword,
        value: [
          t.count,
          t.avg_salary || 0,
          Math.round((t.count / maxCount) * 80 + 20),
          Math.round((t.count / maxCount) * 90 + 10),
          Math.round((t.count / maxCount) * 100),
        ],
        itemStyle: { color: theme.value.color[idx % 7] },
        areaStyle: { color: theme.value.color[idx % 7], opacity: 0.2 },
        lineStyle: { width: 2 },
        symbolSize: 6,
      })),
    }],
    tooltip: {
      trigger: 'item' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
    },
  }
})

// 技术对比柱状图（薪资）
const techCompareOption = computed(() => {
  if (!techTrends.value.length) return {}
  const techs = selectedTechs.value
  const items = techTrends.value.filter(t => techs.includes(t.keyword))

  return {
    backgroundColor: 'transparent',
    legend: {
      data: ['职位数', '平均薪资(k)'],
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    grid: { left: 60, right: 30, top: 40, bottom: 40 },
    xAxis: {
      type: 'category' as const,
      data: items.map(t => t.keyword),
      axisLabel: { color: theme.value.xAxis.axisLabel.color, rotate: 20 },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: theme.value.yAxis.axisLabel.color },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    series: [
      {
        name: '职位数',
        type: 'bar' as const,
        data: items.map((t, idx) => ({
          value: t.count,
          itemStyle: {
            color: theme.value.color[idx % 7],
            borderRadius: [4, 4, 0, 0],
            shadowBlur: theme.value.isDark ? 8 : 0,
            shadowColor: theme.value.color[idx % 7],
          },
        })),
        barGap: '10%',
      },
      {
        name: '平均薪资(k)',
        type: 'bar' as const,
        data: items.map((t, idx) => ({
          value: t.avg_salary ? Math.round(t.avg_salary / 1000) : 0,
          itemStyle: {
            color: theme.value.color[(idx + 2) % 7],
            borderRadius: [4, 4, 0, 0],
          },
        })),
      },
    ],
    tooltip: {
      trigger: 'axis' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
      formatter: (params: any) => {
        const item = params[0]
        const salaryItem = params.find((p: any) => p.seriesName === '平均薪资(k)')
        return `${item.axisValue}<br/>${item.marker} 职位数: ${item.value}<br/>${salaryItem?.marker || ''} 平均薪资: ¥${salaryItem?.value || 0}k`
      },
    },
  }
})

// 公司对比雷达图
const companyRadarOption = computed(() => {
  if (!companies.value.length) return {}
  const selected = companies.value.filter(c => selectedCompanies.value.includes(c.name))
  if (selected.length === 0) return {}

  const maxSalary = Math.max(...selected.map(c => c.avg_salary))
  const maxJobs = Math.max(...selected.map(c => c.job_count))

  return {
    backgroundColor: 'transparent',
    legend: {
      data: selected.map(c => c.name),
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    radar: {
      indicator: [
        { name: '薪资水平', max: maxSalary * 1.2 },
        { name: '职位数量', max: maxJobs * 1.2 },
        { name: '公司规模', max: 5 },
        { name: '发展阶段', max: 5 },
      ],
      axisName: { color: theme.value.legend.textStyle.color },
      splitArea: {
        areaStyle: {
          color: theme.value.isDark
            ? ['rgba(255,255,255,0.02)', 'rgba(255,255,255,0.04)']
            : ['rgba(0,0,0,0.02)', 'rgba(0,0,0,0.04)'],
        },
      },
    },
    series: [{
      type: 'radar' as const,
      data: selected.map((company, idx) => ({
        name: company.name,
        value: [
          company.avg_salary,
          company.job_count * 1000,
          company.size === '2000人以上' ? 5 : company.size === '500-2000人' ? 4 : 3,
          3,
        ],
        itemStyle: { color: theme.value.color[idx % 7] },
        areaStyle: { color: theme.value.color[idx % 7], opacity: 0.25 },
        lineStyle: { width: 2 },
        symbolSize: 6,
      })),
    }],
    tooltip: {
      trigger: 'item' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
    },
  }
})

// 加载城市数据
async function loadCityData() {
  cityLoading.value = true
  cityError.value = null
  try {
    const res = await getCityAnalytics({ limit: 20 })
    if (res.success) cityData.value = res.data
  } catch (e: any) {
    cityError.value = e?.message || '城市数据加载失败'
    pageError.value = '部分数据加载失败'
  } finally {
    cityLoading.value = false
  }
}

// 加载技术数据
async function loadTechData() {
  techLoading.value = true
  techError.value = null
  try {
    const [trendsRes, combosRes] = await Promise.all([
      getTechTrends(20),
      getSkillCombinations(10),
    ])
    techTrends.value = trendsRes.data.keywords
    skillCombinations.value = combosRes.combinations
  } catch (e: any) {
    techError.value = e?.message || '技术数据加载失败'
    pageError.value = '部分数据加载失败'
  } finally {
    techLoading.value = false
  }
}

// 加载公司数据
async function loadCompanyData() {
  companyLoading.value = true
  companyError.value = null
  try {
    companies.value = await getCompanies({ limit: 20 })
  } catch (e: any) {
    companyError.value = e?.message || '公司数据加载失败'
    pageError.value = '部分数据加载失败'
  } finally {
    companyLoading.value = false
  }
}

async function loadAll() {
  pageError.value = null
  await Promise.all([loadCityData(), loadTechData(), loadCompanyData()])
  if (!pageError.value) {
    updateTime.value = new Date().toLocaleString('zh-CN')
  }
}

onMounted(() => {
  loadAll()
})

function exportCSV() {
  alert('导出功能即将上线')
}

function exportReport() {
  const report = {
    cities: selectedCities.value,
    techs: selectedTechs.value,
    companies: selectedCompanies.value,
    generatedAt: new Date().toLocaleString('zh-CN'),
  }
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `对比报告-${new Date().toISOString().slice(0, 10)}.json`
  a.click()
  URL.revokeObjectURL(url)
}

// 可选城市列表
const availableCities = computed(() => {
  return cityData.value?.cities.map(c => c.city) || []
})

// 可选技术列表
const availableTechs = computed(() => {
  return techTrends.value.map(t => t.keyword)
})

// 页面级 KPI
const summaries = computed(() => [
  { label: '对比城市', value: selectedCities.value.length, icon: MapPin },
  { label: '对比技术', value: selectedTechs.value.length, icon: Code2 },
  { label: '对比公司', value: selectedCompanies.value.length, icon: Building2 },
  { label: '数据维度', value: 3, icon: BarChart3 },
])

// 城市对比胜出者
const cityWinner = computed(() => {
  if (!cityData.value) return null
  const selected = cityData.value.cities.filter(c => selectedCities.value.includes(c.city))
  if (!selected.length) return null
  return selected.reduce((a, b) => a.avg_salary > b.avg_salary ? a : b)
})

// 公司对比胜出者
const companyWinner = computed(() => {
  if (!companies.value.length || !selectedCompanies.value.length) return null
  const selected = companies.value.filter(c => selectedCompanies.value.includes(c.name))
  if (!selected.length) return null
  return selected.reduce((a, b) => a.avg_salary > b.avg_salary ? a : b)
})

// 城市对比表格数据（带高亮）
const cityTableData = computed(() => {
  if (!cityData.value) return []
  const selected = cityData.value.cities.filter(c => selectedCities.value.includes(c.city))
  if (!selected.length) return []

  const maxAvg = Math.max(...selected.map(c => c.avg_salary))
  const minAvg = Math.min(...selected.map(c => c.avg_salary))
  const maxJobs = Math.max(...selected.map(c => c.job_count))
  const minJobs = Math.min(...selected.map(c => c.job_count))

  return selected.map(city => ({
    ...city,
    avgHighlight: city.avg_salary === maxAvg ? 'high' : city.avg_salary === minAvg ? 'low' : 'none',
    jobHighlight: city.job_count === maxJobs ? 'high' : city.job_count === minJobs ? 'low' : 'none',
  }))
})
</script>

<template>
  <div class="space-y-5">
    <!-- Page Header -->
    <PageHeader
      title="多维对比"
      subtitle="城市 · 技术 · 公司 · 并排分析"
      :icon="TrendingUp"
      :update-time="updateTime ? `更新于 ${updateTime}` : ''"
    >
      <template #actions>
        <div class="flex items-center gap-2">
          <GlassButton variant="secondary" size="sm" @click="exportReport">
            <FileText class="w-4 h-4 mr-1.5" stroke-width="2" />
            导出报告
          </GlassButton>
          <GlassButton variant="secondary" size="sm" @click="exportCSV">
            <Download class="w-4 h-4 mr-1.5" stroke-width="2" />
            导出数据
          </GlassButton>
        </div>
      </template>
    </PageHeader>

    <!-- 页面级错误 Banner -->
    <div v-if="pageError" class="p-4 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center gap-3">
      <AlertCircle class="w-5 h-5 text-red-500 shrink-0" />
      <div class="text-sm text-red-600 font-medium">{{ pageError }}</div>
    </div>

    <!-- KPI 卡片行 -->
    <div class="grid grid-cols-4 gap-4">
      <KpiCard
        v-for="s in summaries"
        :key="s.label"
        :label="s.label"
        :value="s.value"
        :icon="s.icon"
      />
    </div>

    <!-- 主内容区：平铺展示 -->
    <div class="space-y-6">
      <!-- 城市对比模块 -->
      <div class="space-y-4">
        <div class="flex items-center gap-2">
          <MapPin class="w-5 h-5 text-theme-primary" />
          <h2 class="text-lg font-bold text-theme-dark">城市对比</h2>
          <!-- 胜出者徽章 -->
          <div v-if="cityWinner" class="ml-auto flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-600 text-xs font-semibold dark:bg-amber-900/20 dark:border-amber-800/40 dark:text-amber-400">
            <Trophy class="w-3.5 h-3.5" />
            胜出: {{ cityWinner.city }} ¥{{ (cityWinner.avg_salary/1000).toFixed(1) }}k
          </div>
        </div>

        <div v-if="cityLoading" class="flex items-center justify-center py-20 text-secondary-text">
          加载中...
        </div>
        <template v-else-if="cityData">
          <!-- 城市对比KPI -->
          <div class="grid grid-cols-3 gap-4">
            <KpiCard
              label="对比城市数"
              :value="selectedCities.length"
              :icon="MapPin"
            />
            <KpiCard
              label="平均薪资差距"
              :value="`¥${Math.round((cityData.cities.find(c => c.city === selectedCities[0])?.avg_salary || 0) / 1000) - Math.round((cityData.cities.find(c => c.city === selectedCities[selectedCities.length - 1])?.avg_salary || 0) / 1000)}k`"
              :icon="BarChart3"
            />
            <KpiCard
              label="最高薪资城市"
              :value="cityWinner?.city || '-'"
              :icon="TrendingUp"
            />
          </div>

          <!-- 城市选择 -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">选择对比城市</div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="city in availableCities"
                :key="city"
                class="px-3 py-1.5 rounded-lg text-sm transition-colors"
                :class="selectedCities.includes(city)
                  ? 'bg-theme-light text-theme-primary font-medium'
                  : 'bg-white/50 text-secondary-text hover:bg-white/80 dark:bg-slate-800/50'"
                @click="
                  selectedCities.includes(city)
                    ? selectedCities = selectedCities.filter(c => c !== city)
                    : selectedCities = [...selectedCities, city].slice(0, 6)
                "
              >
                {{ city }}
              </button>
            </div>
          </GlassCard>

          <!-- 对比图表 -->
          <ChartCard title="城市薪资对比" :icon="MapPin" :error="cityError">
            <VChart :option="cityCompareOption" style="height: 350px;" autoresize />
          </ChartCard>

          <!-- 详细数据（差异高亮） -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">详细数据</div>
            <div class="overflow-x-auto">
              <table class="w-full text-sm">
                <thead>
                  <tr class="border-b border-theme-muted">
                    <th class="text-left py-2 px-3 text-secondary-text font-medium">城市</th>
                    <th class="text-right py-2 px-3 text-secondary-text font-medium">平均薪资</th>
                    <th class="text-right py-2 px-3 text-secondary-text font-medium">最低薪资</th>
                    <th class="text-right py-2 px-3 text-secondary-text font-medium">最高薪资</th>
                    <th class="text-right py-2 px-3 text-secondary-text font-medium">职位数</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="city in cityTableData"
                    :key="city.city"
                    class="border-b border-theme-muted/50 hover:bg-white/30"
                  >
                    <td class="py-2 px-3 font-medium text-theme-dark flex items-center gap-2">
                      {{ city.city }}
                      <Trophy v-if="city.city === cityWinner?.city" class="w-3.5 h-3.5 text-amber-500" />
                    </td>
                    <td
                      class="text-right py-2 px-3 tabular-nums font-medium"
                      :class="city.avgHighlight === 'high' ? 'text-green-600 dark:text-green-400' : city.avgHighlight === 'low' ? 'text-red-600 dark:text-red-400' : 'text-theme-primary'"
                    >
                      <div class="flex items-center justify-end gap-1">
                        <ArrowUpRight v-if="city.avgHighlight === 'high'" class="w-3.5 h-3.5" />
                        <ArrowDownRight v-if="city.avgHighlight === 'low'" class="w-3.5 h-3.5" />
                        ¥{{ (city.avg_salary/1000).toFixed(1) }}k
                      </div>
                    </td>
                    <td class="text-right py-2 px-3 text-secondary-text tabular-nums">¥{{ (city.min_salary/1000).toFixed(1) }}k</td>
                    <td class="text-right py-2 px-3 text-secondary-text tabular-nums">¥{{ (city.max_salary/1000).toFixed(1) }}k</td>
                    <td
                      class="text-right py-2 px-3 tabular-nums"
                      :class="city.jobHighlight === 'high' ? 'text-green-600 dark:text-green-400 font-medium' : city.jobHighlight === 'low' ? 'text-red-600 dark:text-red-400' : 'text-secondary-text'"
                    >
                      {{ city.job_count }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </GlassCard>
        </template>
        <div v-else-if="cityError" class="py-10 text-center text-secondary-text text-sm">
          城市数据加载失败
        </div>
      </div>

      <!-- 分割线 -->
      <div class="border-t border-theme-muted/50" />

      <!-- 技术对比模块 -->
      <div class="space-y-4">
        <div class="flex items-center gap-2">
          <Code2 class="w-5 h-5 text-theme-primary" />
          <h2 class="text-lg font-bold text-theme-dark">技术对比</h2>
        </div>

        <div v-if="techLoading" class="flex items-center justify-center py-20 text-secondary-text">
          加载中...
        </div>
        <template v-else-if="techTrends.length">
          <!-- 技术选择 -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">选择对比技术</div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="tech in availableTechs"
                :key="tech"
                class="px-3 py-1.5 rounded-lg text-sm transition-colors"
                :class="selectedTechs.includes(tech)
                  ? 'bg-theme-light text-theme-primary font-medium'
                  : 'bg-white/50 text-secondary-text hover:bg-white/80 dark:bg-slate-800/50'"
                @click="
                  selectedTechs.includes(tech)
                    ? selectedTechs = selectedTechs.filter(t => t !== tech)
                    : selectedTechs = [...selectedTechs, tech].slice(0, 6)
                "
              >
                {{ tech }}
              </button>
            </div>
          </GlassCard>

          <!-- 对比图表：雷达 + bar -->
          <div class="grid grid-cols-2 gap-4">
            <ChartCard title="技术多维能力雷达" :icon="Code2" :error="techError">
              <VChart :option="techRadarOption" style="height: 350px;" autoresize />
            </ChartCard>
            <ChartCard title="技术薪资与职位数对比" :icon="Code2" :error="techError">
              <VChart :option="techCompareOption" style="height: 350px;" autoresize />
            </ChartCard>
          </div>

          <!-- 技术组合 -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">热门技术组合</div>
            <div class="grid grid-cols-2 gap-3">
              <div
                v-for="combo in skillCombinations.slice(0, 8)"
                :key="combo.skills.join('+')"
                class="p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
              >
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="(skill, idx) in combo.skills"
                    :key="skill"
                    class="px-2 py-0.5 text-xs rounded-full"
                    :class="idx === 0 ? 'bg-theme-light text-theme-primary' : 'bg-gray-100 text-secondary-text dark:bg-slate-700 dark:text-slate-400'"
                  >
                    {{ skill }}
                  </span>
                </div>
                <div class="flex justify-between mt-2 text-xs">
                  <span class="text-secondary-text">{{ combo.count }} 个职位</span>
                  <span v-if="combo.avg_salary" class="text-theme-primary font-medium">
                    ¥{{ (combo.avg_salary/1000).toFixed(1) }}k
                  </span>
                </div>
              </div>
            </div>
          </GlassCard>
        </template>
        <div v-else-if="techError" class="py-10 text-center text-secondary-text text-sm">
          技术数据加载失败
        </div>
      </div>

      <!-- 分割线 -->
      <div class="border-t border-theme-muted/50" />

      <!-- 公司对比模块 -->
      <div class="space-y-4">
        <div class="flex items-center gap-2">
          <Building2 class="w-5 h-5 text-theme-primary" />
          <h2 class="text-lg font-bold text-theme-dark">公司对比</h2>
          <!-- 胜出者徽章 -->
          <div v-if="companyWinner" class="ml-auto flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-600 text-xs font-semibold dark:bg-amber-900/20 dark:border-amber-800/40 dark:text-amber-400">
            <Trophy class="w-3.5 h-3.5" />
            胜出: {{ companyWinner.name }}
          </div>
        </div>

        <div v-if="companyLoading" class="flex items-center justify-center py-20 text-secondary-text">
          加载中...
        </div>
        <template v-else-if="companies.length">
          <!-- 公司选择 -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">选择对比公司 (最多4家)</div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="company in companies.slice(0, 15)"
                :key="company.id"
                class="px-3 py-1.5 rounded-lg text-sm transition-colors truncate max-w-[150px]"
                :class="selectedCompanies.includes(company.name)
                  ? 'bg-theme-light text-theme-primary font-medium'
                  : 'bg-white/50 text-secondary-text hover:bg-white/80 dark:bg-slate-800/50'"
                @click="
                  selectedCompanies.includes(company.name)
                    ? selectedCompanies = selectedCompanies.filter(n => n !== company.name)
                    : selectedCompanies = [...selectedCompanies, company.name].slice(0, 4)
                "
              >
                {{ company.name }}
              </button>
            </div>
          </GlassCard>

          <div v-if="selectedCompanies.length > 0" class="space-y-4">
            <!-- 雷达图 -->
            <ChartCard title="公司综合对比" :icon="Building2" :error="companyError">
              <VChart :option="companyRadarOption" style="height: 350px;" autoresize />
            </ChartCard>

            <!-- 能力评分卡片 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">能力评分</div>
              <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
                <div
                  v-for="(dim, dIdx) in [
                    { name: '薪资水平', key: 'avg_salary', max: 50000, unit: '¥' },
                    { name: '职位数量', key: 'job_count', max: 100, unit: '' },
                    { name: '公司规模', key: 'size', max: 5, unit: '级' },
                    { name: '发展阶段', key: 'stage', max: 5, unit: '级' },
                  ]"
                  :key="dim.name"
                  class="p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
                >
                  <div class="text-xs text-secondary-text mb-1">{{ dim.name }}</div>
                  <div class="space-y-1.5">
                    <div
                      v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                      :key="company.id + dim.key"
                      class="flex items-center justify-between"
                    >
                      <span class="text-xs truncate max-w-[80px]" :style="{ color: theme.color[companies.indexOf(company) % 7] }">{{ company.name }}</span>
                      <span class="text-xs font-bold tabular-nums">
                        <template v-if="dim.key === 'avg_salary'">¥{{ (company.avg_salary/1000).toFixed(1) }}k</template>
                        <template v-else-if="dim.key === 'job_count'">{{ company.job_count }}</template>
                        <template v-else-if="dim.key === 'size'">{{ company.size === '2000人以上' ? 5 : company.size === '500-2000人' ? 4 : 3 }}级</template>
                        <template v-else>3级</template>
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </GlassCard>

            <!-- 对比详情 -->
            <div class="grid grid-cols-2 gap-4">
              <GlassCard class="p-4">
                <div class="text-sm font-semibold text-theme-dark mb-3">薪资对比</div>
                <div class="space-y-2">
                  <div
                    v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                    :key="company.id"
                    class="flex items-center justify-between p-2 rounded-lg bg-white/50 dark:bg-slate-800/40"
                  >
                    <div class="flex items-center gap-2">
                      <span class="text-sm text-theme-dark truncate max-w-[120px]">{{ company.name }}</span>
                      <Trophy v-if="company.name === companyWinner?.name" class="w-3.5 h-3.5 text-amber-500" />
                    </div>
                    <span
                      class="font-semibold tabular-nums"
                      :class="company.name === companyWinner?.name ? 'text-green-600 dark:text-green-400' : 'text-theme-primary'"
                    >
                      ¥{{ (company.avg_salary/1000).toFixed(1) }}k
                    </span>
                  </div>
                </div>
              </GlassCard>
              <GlassCard class="p-4">
                <div class="text-sm font-semibold text-theme-dark mb-3">职位数对比</div>
                <div class="space-y-2">
                  <div
                    v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                    :key="company.id"
                    class="flex items-center justify-between p-2 rounded-lg bg-white/50 dark:bg-slate-800/40"
                  >
                    <span class="text-sm text-theme-dark truncate max-w-[120px]">{{ company.name }}</span>
                    <span class="font-semibold text-theme-primary">{{ company.job_count }}</span>
                  </div>
                </div>
              </GlassCard>
            </div>

            <!-- 公司列表 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">公司详情</div>
              <div class="space-y-3">
                <div
                  v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                  :key="company.id"
                  class="p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
                  :class="company.name === companyWinner?.name ? 'border-amber-300 dark:border-amber-700/50 bg-amber-50/30 dark:bg-amber-900/10' : ''"
                >
                  <div class="flex items-start justify-between">
                    <div>
                      <div class="flex items-center gap-2">
                        <div class="font-semibold text-theme-dark">{{ company.name }}</div>
                        <span v-if="company.name === companyWinner?.name" class="px-2 py-0.5 text-[10px] rounded-full bg-amber-100 text-amber-600 font-bold dark:bg-amber-900/30 dark:text-amber-400">胜出</span>
                      </div>
                      <div class="text-xs text-secondary-text mt-1">
                        {{ company.size }} · {{ company.industry }}
                      </div>
                    </div>
                    <div class="text-right">
                      <div class="font-semibold text-theme-primary">{{ company.job_count }} 个职位</div>
                      <div class="text-xs text-secondary-text">
                        ¥{{ (company.avg_salary/1000).toFixed(1) }}k 均薪
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </GlassCard>
          </div>
          <div v-else class="text-center py-10 text-secondary-text text-sm">
            请选择要对比的公司
          </div>
        </template>
        <div v-else-if="companyError" class="py-10 text-center text-secondary-text text-sm">
          公司数据加载失败
        </div>
      </div>
    </div>
  </div>
</template>
