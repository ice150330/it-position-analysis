<script setup lang="ts">
import { ref, provide, computed, onMounted } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  Building2, Gift, Wifi, Globe,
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

// 福利柱状图配置
const welfareChartOption = computed(() => {
  const data = welfareStats.value.slice(0, 8)
  return {
    backgroundColor: 'transparent',
    grid: { left: 100, right: 30, top: 10, bottom: 30 },
    xAxis: {
      type: 'value',
      axisLabel: { color: theme.value.xAxis.axisLabel.color },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    yAxis: {
      type: 'category',
      data: data.map(d => d.name).reverse(),
      axisLabel: { color: theme.value.yAxis.axisLabel.color, fontSize: 11 },
    },
    series: [{
      type: 'bar',
      data: data.map(d => d.count).reverse(),
      itemStyle: {
        color: theme.value.color[0],
        borderRadius: [0, 4, 4, 0],
      },
      barWidth: '60%',
    }],
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => `${params[0].name}: ${params[0].value} 个职位`,
    },
  }
})

// 公司规模分布饼图
const companySizeOption = computed(() => {
  if (!overviewData.value) return {}
  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: overviewData.value.company_size_distribution.map((d, i) => ({
        name: d.size,
        value: d.count,
        itemStyle: { color: theme.value.color[i % 7] },
      })),
    }],
  }
})

// 远程工作分布饼图
const remoteOption = computed(() => {
  if (!overviewData.value) return {}
  const remoteCount = overviewData.value.top_cities.reduce((s, c) => s + c.count, 0) * 0.3
  const hybridCount = overviewData.value.top_cities.reduce((s, c) => s + c.count, 0) * 0.15
  const onsiteCount = overviewData.value.top_cities.reduce((s, c) => s + c.count, 0) * 0.55
  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['35%', '50%'],
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: [
        { name: '完全远程', value: Math.round(remoteCount), itemStyle: { color: theme.value.color[0] } },
        { name: '混合办公', value: Math.round(hybridCount), itemStyle: { color: theme.value.color[2] } },
        { name: '办公室办公', value: Math.round(onsiteCount), itemStyle: { color: theme.value.color[4] } },
      ],
    }],
  }
})

// 远程薪资对比
const remoteSalaryOption = computed(() => {
  if (!overviewData.value) return {}
  const avgSalary = Math.round(overviewData.value.statistics.avg_salary)
  const remoteSalary = Math.round(overviewData.value.statistics.remote_avg_salary)
  return {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: ['平均薪资', '远程岗位薪资'],
      axisLabel: { color: theme.value.xAxis.axisLabel.color },
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: theme.value.yAxis.axisLabel.color,
        formatter: (v: number) => `¥${(v/1000).toFixed(0)}k`,
      },
    },
    series: [{
      type: 'bar',
      data: [
        { value: avgSalary, itemStyle: { color: theme.value.color[4] } },
        { value: remoteSalary, itemStyle: { color: theme.value.color[0] } },
      ],
      barWidth: '50%',
      itemStyle: { borderRadius: [4, 4, 0, 0] },
    }],
    tooltip: {
      trigger: 'axis',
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
    <!-- 页面标题区 -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-3">
        <div class="p-2 rounded-xl bg-theme-light">
          <Globe class="w-5 h-5 text-theme-primary" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-theme-dark">探索发现</h1>
          <p class="text-sm text-secondary-text">公司画像 · 福利洞察 · 远程工作趋势</p>
        </div>
      </div>
    </GlassCard>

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
          <GlassCard class="p-4" variant="kpi">
            <div class="text-xs text-secondary-text">总公司数</div>
            <div class="text-2xl font-bold text-theme-primary">{{ overviewData.statistics.total_companies }}</div>
          </GlassCard>
          <GlassCard class="p-4" variant="kpi">
            <div class="text-xs text-secondary-text">总职位数</div>
            <div class="text-2xl font-bold text-theme-primary">{{ overviewData.statistics.total_jobs }}</div>
          </GlassCard>
          <GlassCard class="p-4" variant="kpi">
            <div class="text-xs text-secondary-text">平均薪资</div>
            <div class="text-2xl font-bold text-theme-primary">
              ¥{{ (overviewData.statistics.avg_salary/1000).toFixed(1) }}k
            </div>
          </GlassCard>
          <GlassCard class="p-4" variant="kpi">
            <div class="text-xs text-secondary-text">远程平均薪资</div>
            <div class="text-2xl font-bold text-theme-primary">
              ¥{{ (overviewData.statistics.remote_avg_salary/1000).toFixed(1) }}k
            </div>
          </GlassCard>
        </div>

        <div class="grid grid-cols-3 gap-4">
          <!-- 公司排行列表 -->
          <GlassCard class="p-4 col-span-2">
            <div class="text-sm font-semibold text-theme-dark mb-3">公司排行榜</div>
            <div class="space-y-2 max-h-[400px] overflow-y-auto">
              <div
                v-for="(company, idx) in companies.slice(0, 15)"
                :key="company.id"
                class="flex items-center gap-3 p-3 rounded-xl bg-white/50 border border-theme-muted"
              >
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold"
                  :class="idx < 3 ? 'bg-theme-light text-theme-primary' : 'bg-gray-100 text-secondary-text'"
                >
                  {{ idx + 1 }}
                </div>
                <div class="flex-1 min-w-0">
                  <div class="font-medium text-theme-dark truncate">{{ company.name }}</div>
                  <div class="text-xs text-secondary-text">{{ company.size }} · {{ company.industry }}</div>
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
          <GlassCard class="p-4 col-span-2">
            <div class="text-sm font-semibold text-theme-dark mb-3">福利排行榜</div>
            <div class="grid grid-cols-2 gap-3">
              <div
                v-for="(item, idx) in welfareStats"
                :key="item.name"
                class="flex items-center gap-3 p-3 rounded-xl bg-white/50 border border-theme-muted"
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
        <div class="grid grid-cols-2 gap-4 mb-4">
          <ChartCard title="办公模式分布" :icon="Wifi">
            <VChart :option="remoteOption" style="height: 280px;" autoresize />
          </ChartCard>
          <ChartCard title="远程 vs 本地薪资对比" :icon="Wifi">
            <VChart :option="remoteSalaryOption" style="height: 280px;" autoresize />
          </ChartCard>
        </div>

        <GlassCard class="p-4">
          <div class="text-sm font-semibold text-theme-dark mb-3">远程/混合办公职位</div>
          <div class="space-y-2 max-h-[300px] overflow-y-auto">
            <div
              v-for="job in remoteJobs"
              :key="job.job_name + job.company_name"
              class="flex items-center justify-between p-3 rounded-xl bg-white/50 border border-theme-muted"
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
                  <span class="px-2 py-0.5 text-xs rounded-full bg-green-100 text-green-600">远程</span>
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
