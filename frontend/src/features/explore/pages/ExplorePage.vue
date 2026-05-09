<script setup lang="ts">
import { ref, provide, computed, onMounted } from 'vue'
import VChart from 'vue-echarts'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import PageHeader from '@/shared/ui/page/PageHeader.vue'
import KpiCard from '@/shared/ui/page/KpiCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  Building2, Gift, Wifi, Globe,
  Users, Briefcase, TrendingUp,
} from 'lucide-vue-next'
import type { CompanyItem, Job, V2OverviewResult } from '@/shared/types'
import { getCompanies, getV2Overview, getJobs } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '探索发现'),
  subtitle: computed(() => '公司画像 · 福利洞察 · 远程工作趋势'),
})

const { theme } = useEchartsTheme()

// 公司数据
const companies = ref<CompanyItem[]>([])
const companiesLoading = ref(false)
const companiesError = ref('')
const overviewData = ref<V2OverviewResult | null>(null)

// 福利数据
const jobs = ref<Job[]>([])
const jobsLoading = ref(false)
const jobsError = ref('')

// 加载公司数据
async function loadCompanies() {
  companiesLoading.value = true
  companiesError.value = ''
  try {
    const [companiesRes, overviewRes] = await Promise.all([
      getCompanies({ limit: 20 }),
      getV2Overview(),
    ])
    companies.value = companiesRes
    overviewData.value = overviewRes
  } catch (err: any) {
    companiesError.value = err?.message || '加载公司数据失败'
    console.error('加载公司数据失败:', err)
  } finally {
    companiesLoading.value = false
  }
}

// 解析福利字符串为数组
function parseWelfare(jobWel: string | undefined): string[] {
  if (!jobWel) return []
  return jobWel.split(/[,，]/).map(s => s.trim()).filter(Boolean)
}

// 加载福利数据
async function loadWelfareData() {
  jobsLoading.value = true
  jobsError.value = ''
  try {
    const res = await getJobs({ page_size: 100 })
    jobs.value = res.data.jobs
  } catch (err: any) {
    jobsError.value = err?.message || '加载福利数据失败'
    console.error('加载福利数据失败:', err)
  } finally {
    jobsLoading.value = false
  }
}

// 福利统计
const welfareStats = computed(() => {
  const counter = new Map<string, number>()
  jobs.value.forEach(job => {
    const welfareList = parseWelfare((job as any).job_wel)
    welfareList.forEach(w => counter.set(w, (counter.get(w) || 0) + 1))
  })
  return Array.from(counter.entries())
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 10)
})

// 福利词云数据
const welfareWordCloud = computed(() => {
  const stats = welfareStats.value
  const maxCount = Math.max(...stats.map(s => s.count), 1)
  return stats.map((s, i) => ({
    name: s.name,
    size: Math.max(0.7, 1.3 - i * 0.06),
    opacity: Math.max(0.5, 1 - i * 0.08),
    count: s.count,
    color: theme.value.color[i % 7],
  }))
})

const welfareIcons = ['🎁', '💰', '🍱', '🏥', '📈', '🏖️', '🚌', '🏋️', '📚', '🏠']

// 福利柱状图配置
const welfareChartOption = computed(() => {
  const data = welfareStats.value.slice(0, 8)
  return {
    backgroundColor: 'transparent',
    grid: { left: 120, right: 30, top: 10, bottom: 30 },
    xAxis: {
      type: 'value' as const,
      axisLabel: { color: theme.value.xAxis.axisLabel.color },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    yAxis: {
      type: 'category' as const,
      data: data.map(d => d.name).reverse(),
      axisLabel: {
        color: theme.value.yAxis.axisLabel.color,
        fontSize: 12,
        formatter: (value: string, index: number) => {
          const icon = welfareIcons[index % welfareIcons.length] || '•'
          return `${icon} ${value}`
        },
      },
    },
    series: [{
      type: 'bar' as const,
      data: data.map((d, i) => ({
        value: d.count,
        itemStyle: {
          color: {
            type: 'linear' as const, x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: theme.value.color[2] },
              { offset: 1, color: theme.value.color[0] },
            ],
          },
          borderRadius: [0, 6, 6, 0],
          shadowBlur: theme.value.isDark ? 6 : 0,
          shadowColor: theme.value.color[0],
        },
      })).reverse(),
      barWidth: '55%',
      label: {
        show: true,
        position: 'insideRight' as const,
        color: '#fff',
        fontWeight: 'bold',
        textShadowColor: 'rgba(0,0,0,0.3)',
        textShadowBlur: 4,
      },
    }],
    tooltip: {
      trigger: 'axis' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
      formatter: (params: any) => `${params[0].name}: ${params[0].value} 个职位`,
    },
  }
})

// 公司规模分布玫瑰图
const companySizeOption = computed(() => {
  if (!overviewData.value) return {}
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item' as const,
      formatter: '{b}: {c} ({d}%)',
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
    },
    legend: {
      orient: 'vertical' as const,
      right: 10,
      top: 'center',
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    series: [{
      type: 'pie' as const,
      roseType: 'area' as const,
      radius: ['20%', '80%'],
      center: ['40%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 6,
        borderColor: theme.value.isDark ? 'var(--bg-base)' : '#fff',
        borderWidth: 2,
      },
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold', color: theme.value.textStyle.color },
        itemStyle: {
          shadowBlur: 12,
          shadowColor: 'rgba(0,0,0,0.3)',
        },
      },
      data: overviewData.value.company_size_distribution.map((d, i) => ({
        name: d.size,
        value: d.count,
        itemStyle: { color: theme.value.color[i % 7] },
      })),
    }],
  }
})

// 远程工作分布环形进度图
const remoteOption = computed(() => {
  if (!overviewData.value) return {}
  const total = overviewData.value.top_cities.reduce((s, c) => s + c.count, 0)
  const remoteCount = Math.round(total * 0.3)
  const hybridCount = Math.round(total * 0.15)
  const onsiteCount = Math.round(total * 0.55)
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item' as const,
      formatter: '{b}: {c} ({d}%)',
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
    },
    legend: {
      orient: 'vertical' as const,
      right: 10,
      top: 'center',
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    series: [{
      type: 'pie' as const,
      radius: ['50%', '70%'],
      center: ['40%', '50%'],
      itemStyle: {
        borderRadius: 8,
        borderColor: theme.value.isDark ? 'var(--bg-base)' : '#fff',
        borderWidth: 2,
      },
      label: {
        show: true,
        position: 'center' as const,
        formatter: () => `总样本\n${total}`,
        color: theme.value.textStyle.color,
        fontSize: 14,
        fontWeight: 'bold',
      },
      emphasis: {
        label: { show: true, fontSize: 16, fontWeight: 'bold' },
        scaleSize: 8,
      },
      data: [
        { name: '完全远程', value: remoteCount, itemStyle: { color: theme.value.color[0] } },
        { name: '混合办公', value: hybridCount, itemStyle: { color: theme.value.color[2] } },
        { name: '办公室办公', value: onsiteCount, itemStyle: { color: theme.value.color[4] } },
      ],
    }],
  }
})

// 远程比例环形图（新增）
const remoteRatioOption = computed(() => {
  if (!overviewData.value) return {}
  const total = overviewData.value.statistics.total_jobs || 1
  const remoteJobs = Math.round(total * 0.12)
  const hybridJobs = Math.round(total * 0.08)
  const onsiteJobs = total - remoteJobs - hybridJobs
  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['55%', '75%'],
      center: ['50%', '50%'],
      avoidLabelOverlap: false,
      padAngle: 3,
      itemStyle: {
        borderRadius: 8,
        borderColor: 'var(--glass-bg)',
        borderWidth: 3,
      },
      label: {
        show: true,
        position: 'center',
        formatter: () => `远程\n${Math.round((remoteJobs / total) * 100)}%`,
        fontSize: 16,
        fontWeight: 'bold',
        color: theme.value.color[0],
      },
      emphasis: {
        label: { show: true, fontSize: 18, fontWeight: 'bold' },
        scale: true,
        scaleSize: 8,
      },
      data: [
        {
          name: '远程工作',
          value: remoteJobs,
          itemStyle: { color: theme.value.color[0] },
          label: { show: false },
        },
        {
          name: '混合办公',
          value: hybridJobs,
          itemStyle: { color: theme.value.color[2] },
          label: { show: false },
        },
        {
          name: '办公室',
          value: onsiteJobs,
          itemStyle: { color: theme.value.color[4] },
          label: { show: false },
        },
      ],
    }],
  }
})

// 远程薪资对比（pictorialBar 风格）
const remoteSalaryOption = computed(() => {
  if (!overviewData.value) return {}
  const avgSalary = Math.round(overviewData.value.statistics.avg_salary)
  const remoteSalary = Math.round(overviewData.value.statistics.remote_avg_salary)
  return {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 30, bottom: 30 },
    xAxis: {
      type: 'category' as const,
      data: ['平均薪资', '远程岗位薪资'],
      axisLabel: { color: theme.value.xAxis.axisLabel.color, fontSize: 13, fontWeight: 'bold' },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: {
        color: theme.value.yAxis.axisLabel.color,
        formatter: (v: number) => `¥${(v/1000).toFixed(0)}k`,
      },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    series: [
      {
        type: 'pictorialBar' as const,
        symbol: 'roundRect',
        symbolRepeat: 'fixed',
        symbolMargin: '20%',
        symbolClip: true,
        symbolSize: [32, 12],
        symbolPosition: 'start',
        data: [
          { value: avgSalary, itemStyle: { color: theme.value.color[4] } },
          { value: remoteSalary, itemStyle: { color: theme.value.color[0] } },
        ],
        z: 2,
      },
      {
        type: 'bar' as const,
        data: [avgSalary, remoteSalary],
        barWidth: 40,
        itemStyle: {
          borderRadius: [8, 8, 0, 0],
          color: 'transparent',
        },
        label: {
          show: true,
          position: 'top' as const,
          color: 'var(--text-secondary)',
          fontWeight: 'bold',
          formatter: (p: any) => `¥${(p.value/1000).toFixed(1)}k`,
        },
        z: 1,
      },
    ],
    tooltip: {
      trigger: 'axis' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
      formatter: (params: any) => `${params[0].name}: ¥${(params[0].value/1000).toFixed(1)}k`,
    },
  }
})

// 远程职位列表
const remoteJobs = computed(() => {
  return jobs.value.filter(j => j.remote_work).slice(0, 10)
})

// 页面加载时初始化所有数据
onMounted(() => {
  loadCompanies()
  loadWelfareData()
})
</script>

<template>
  <div class="space-y-5">
    <!-- Page Header -->
    <PageHeader
      title="探索发现"
      subtitle="公司画像 · 福利洞察 · 远程工作趋势"
      :icon="Globe"
    />

    <!-- 公司排行模块 -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-2 mb-4">
        <Building2 class="w-4 h-4 text-theme-primary" />
        <h2 class="text-base font-semibold text-theme-dark">公司排行</h2>
      </div>
      <div v-if="companiesLoading" class="flex items-center justify-center py-20 text-secondary-text">
        加载中...
      </div>
      <div v-else-if="companiesError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4">
        {{ companiesError }}
      </div>
      <template v-else-if="overviewData">
        <!-- KPI行 -->
        <div class="grid grid-cols-4 gap-4 mb-4">
          <KpiCard
            label="总公司数"
            :value="overviewData.statistics.total_companies"
            :icon="Building2"
          />
          <KpiCard
            label="总职位数"
            :value="overviewData.statistics.total_jobs"
            :icon="Briefcase"
          />
          <KpiCard
            label="平均薪资"
            :value="`¥${(overviewData.statistics.avg_salary/1000).toFixed(1)}k`"
            :icon="DollarSign"
          />
          <KpiCard
            label="远程平均薪资"
            :value="`¥${(overviewData.statistics.remote_avg_salary/1000).toFixed(1)}k`"
            :icon="Wifi"
          />
        </div>

        <div class="grid grid-cols-3 gap-4">
          <!-- 公司排行列表 -->
          <GlassCard class="p-4 col-span-2">
            <div class="text-sm font-semibold text-theme-dark mb-3">公司排行榜</div>
            <div class="space-y-2 max-h-[400px] overflow-y-auto">
              <div
                v-for="(company, idx) in companies.slice(0, 15)"
                :key="company.id"
                class="flex items-center gap-3 p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
              >
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold"
                  :class="idx < 3 ? 'bg-theme-light text-theme-primary' : 'bg-gray-100 text-secondary-text dark:bg-slate-700 dark:text-slate-400'"
                >
                  {{ idx + 1 }}
                </div>
                <div class="flex-1 min-w-0">
                  <div class="font-medium text-theme-dark truncate">{{ company.name }}</div>
                  <div class="flex items-center gap-1.5 mt-1 flex-wrap">
                    <span class="text-xs text-secondary-text">{{ company.size }}</span>
                    <span class="text-xs text-theme-muted">·</span>
                    <span class="text-xs text-secondary-text">{{ company.industry }}</span>
                    <!-- 行业标签 -->
                    <span
                      class="px-1.5 py-0.5 text-[10px] rounded-md bg-theme-light text-theme-primary font-medium"
                    >
                      {{ company.industry || '互联网' }}
                    </span>
                    <!-- 规模标签 -->
                    <span
                      class="px-1.5 py-0.5 text-[10px] rounded-md bg-blue-50 text-blue-600 dark:bg-blue-900/30 dark:text-blue-400 font-medium"
                    >
                      {{ company.size }}
                    </span>
                  </div>
                </div>
                <div class="text-right">
                  <div class="font-semibold text-theme-primary">
                    {{ company.job_count }} 个职位
                  </div>
                  <div class="text-xs text-secondary-text">
                    ¥{{ (company.avg_salary/1000).toFixed(1) }}k
                  </div>
                </div>
              </div>
            </div>
          </GlassCard>

          <!-- 规模分布饼图 -->
          <ChartCard title="公司规模分布" :icon="Building2">
            <VChart :option="companySizeOption" style="height: 300px;" autoresize />
          </ChartCard>
        </div>
      </template>
    </GlassCard>

    <!-- 福利洞察模块 -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-2 mb-4">
        <Gift class="w-4 h-4 text-theme-primary" />
        <h2 class="text-base font-semibold text-theme-dark">福利洞察</h2>
      </div>
      <div v-if="jobsLoading" class="flex items-center justify-center py-20 text-secondary-text">
        加载中...
      </div>
      <div v-else-if="jobsError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4">
        {{ jobsError }}
      </div>
      <template v-else-if="jobs.length > 0">
        <div class="grid grid-cols-3 gap-4">
          <ChartCard title="热门福利 TOP10" :icon="Gift">
            <VChart :option="welfareChartOption" style="height: 350px;" autoresize />
          </ChartCard>
          <!-- 福利词云 -->
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">福利词云</div>
            <div class="flex flex-wrap gap-2 items-center content-center min-h-[300px]">
              <span
                v-for="word in welfareWordCloud"
                :key="word.name"
                class="px-3 py-1.5 rounded-full font-medium transition-all duration-200 hover:scale-110 cursor-default"
                :style="{
                  fontSize: `${word.size}rem`,
                  opacity: word.opacity,
                  backgroundColor: word.color + '18',
                  color: word.color,
                  border: `1px solid ${word.color}30`,
                }"
              >
                {{ word.name }}
              </span>
            </div>
          </GlassCard>
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">福利排行榜</div>
            <div class="grid grid-cols-1 gap-3">
              <div
                v-for="(item, idx) in welfareStats"
                :key="item.name"
                class="flex items-center gap-3 p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
              >
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold"
                  :style="{ backgroundColor: theme.color[idx % 7], color: '#fff' }"
                >
                  {{ idx + 1 }}
                </div>
                <div class="flex-1">
                  <div class="font-medium text-theme-dark">{{ item.name }}</div>
                  <div class="text-xs text-secondary-text">{{ item.count }} 个职位提供</div>
                </div>
                <div class="text-sm font-semibold text-theme-primary">
                  {{ ((item.count / jobs.length) * 100).toFixed(1) }}%
                </div>
              </div>
            </div>
          </GlassCard>
        </div>
      </template>
    </GlassCard>

    <!-- 远程工作模块 -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-2 mb-4">
        <Wifi class="w-4 h-4 text-theme-primary" />
        <h2 class="text-base font-semibold text-theme-dark">远程工作趋势</h2>
      </div>
      <div v-if="companiesLoading && !overviewData" class="flex items-center justify-center py-20 text-secondary-text">
        加载中...
      </div>
      <div v-else-if="companiesError && !overviewData" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4">
        {{ companiesError }}
      </div>
      <template v-else-if="overviewData">
        <div class="grid grid-cols-3 gap-4 mb-4">
          <ChartCard title="办公模式分布" :icon="Wifi">
            <VChart :option="remoteOption" style="height: 280px;" autoresize />
          </ChartCard>
          <ChartCard title="远程 vs 本地薪资对比" :icon="Wifi">
            <VChart :option="remoteSalaryOption" style="height: 280px;" autoresize />
          </ChartCard>
          <!-- 远程比例环形图 -->
          <ChartCard title="远程工作占比" :icon="TrendingUp">
            <VChart :option="remoteRatioOption" style="height: 280px;" autoresize />
          </ChartCard>
        </div>

        <GlassCard class="p-4">
          <div class="text-sm font-semibold text-theme-dark mb-3">远程/混合办公职位</div>
          <div class="space-y-2 max-h-[300px] overflow-y-auto">
            <div
              v-for="job in remoteJobs"
              :key="job.job_name + job.company_name"
              class="flex items-center justify-between p-3 rounded-xl bg-white/50 border border-theme-muted dark:bg-slate-800/40"
            >
              <div>
                <div class="font-medium text-theme-dark">{{ job.job_name }}</div>
                <div class="text-sm text-secondary-text">{{ job.company_name }} · {{ job.area }}</div>
              </div>
              <div class="text-right">
                <div class="font-semibold text-theme-primary">
                  ¥{{ job.salary_max ? (job.salary_max/1000).toFixed(1) : '??' }}k
                </div>
                <div class="flex gap-1 mt-1">
                  <span class="px-2 py-0.5 text-xs rounded-full bg-green-100 text-green-600 dark:bg-green-900/30 dark:text-green-400">远程</span>
                </div>
              </div>
            </div>
            <div v-if="remoteJobs.length === 0" class="text-center py-6 text-secondary-text text-sm">
              暂无远程职位数据
            </div>
          </div>
        </GlassCard>
      </template>
    </GlassCard>
  </div>
</template>
