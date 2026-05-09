<script setup lang="ts">
import { ref, provide, computed, onMounted } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  DollarSign, Info, AlertTriangle, Search,
} from 'lucide-vue-next'
import type { MiningPredictResult, MiningFormValues, ClusterData, AnomalyData, JobRecommendation } from '@/shared/types'
import { miningPredict, getClusterData, getAnomalies, recommendJobs } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '智能挖掘'),
  subtitle: computed(() => 'AI 薪资预测 · 聚类分析 · 异常检测 · 职位推荐'),
})

const { theme } = useEchartsTheme()

const predictResult = ref<MiningPredictResult | null>(null)
const predictLoading = ref(false)
const predictError = ref('')

// 聚类数据
const clusterData = ref<ClusterData | null>(null)
const clusterLoading = ref(false)
const clusterError = ref('')

// 异常检测数据
const anomalyData = ref<AnomalyData | null>(null)
const anomalyLoading = ref(false)
const anomalyError = ref('')

// 职位推荐数据
const recommendData = ref<JobRecommendation[]>([])
const recommendLoading = ref(false)
const recommendError = ref('')
const recommendQuery = ref('')

// 薪资预测表单
const form = ref<MiningFormValues>({
  experience: 1,
  education: 1,
  city: '北京',
  tech: [],
})

const experienceOptions = [
  { label: '应届', value: 0 },
  { label: '1-3年', value: 1 },
  { label: '3-5年', value: 2 },
  { label: '5-10年', value: 3 },
  { label: '10年+', value: 4 },
]

const educationOptions = [
  { label: '大专', value: 0 },
  { label: '本科', value: 1 },
  { label: '硕士', value: 2 },
  { label: '博士', value: 3 },
]

const cityOptions = ['北京', '上海', '深圳', '杭州', '广州', '成都']
const techOptions = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI/ML', '算法']

async function handlePredict() {
  predictLoading.value = true
  predictError.value = ''
  try {
    const res = await miningPredict({
      experience: form.value.experience,
      education: (form.value.education ?? 0) + 1,
      tech_stack: form.value.tech || [],
      city: form.value.city,
    })
    if (res.success) predictResult.value = res.data
  } catch (err: any) {
    predictError.value = err?.message || '薪资预测失败'
    console.error('薪资预测失败:', err)
  } finally {
    predictLoading.value = false
  }
}

// 聚类散点图配置
const clusterScatterOption = computed(() => {
  if (!clusterData.value) return {}
  return {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 30, bottom: 40 },
    xAxis: {
      type: 'category',
      data: clusterData.value.clusters.map(c => `聚类${c.cluster_id}`),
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
      type: 'scatter',
      data: clusterData.value.scatter_data.map(d => [d.cluster, d.salary, d.job_name, d.city]),
      symbolSize: 10,
      itemStyle: {
        color: (params: any) => theme.value.color[params.data[0] % 7],
      },
    }],
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => `${params.data[2]}<br/>城市: ${params.data[3]}<br/>薪资: ¥${params.data[1]}k`,
    },
  }
})

async function loadClusterData() {
  clusterLoading.value = true
  clusterError.value = ''
  try {
    const res = await getClusterData(5)
    if (res.success) clusterData.value = res.data
  } catch (err: any) {
    clusterError.value = err?.message || '加载聚类数据失败'
    console.error('加载聚类数据失败:', err)
  } finally {
    clusterLoading.value = false
  }
}

async function loadAnomalyData() {
  anomalyLoading.value = true
  anomalyError.value = ''
  try {
    const res = await getAnomalies(1.5)
    if (res.success) anomalyData.value = res.data
  } catch (err: any) {
    anomalyError.value = err?.message || '加载异常数据失败'
    console.error('加载异常数据失败:', err)
  } finally {
    anomalyLoading.value = false
  }
}

async function handleRecommend() {
  if (!recommendQuery.value.trim()) return
  recommendLoading.value = true
  recommendError.value = ''
  try {
    const res = await recommendJobs({ query: recommendQuery.value, top_k: 10 })
    if (res.success) recommendData.value = res.data.recommendations
  } catch (err: any) {
    recommendError.value = err?.message || '职位推荐失败'
    console.error('职位推荐失败:', err)
  } finally {
    recommendLoading.value = false
  }
}

// 页面加载时初始化数据
onMounted(() => {
  loadClusterData()
  loadAnomalyData()
})
</script>

<template>
  <div class="space-y-5">
    <!-- 页面标题区 -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-3">
        <div class="p-2 rounded-xl bg-theme-light">
          <Search class="w-5 h-5 text-theme-primary" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-theme-dark">智能挖掘</h1>
          <p class="text-sm text-secondary-text">AI 薪资预测 · 聚类分析 · 异常检测 · 职位推荐</p>
        </div>
      </div>
    </GlassCard>

    <!-- 薪资预测模块（占1/2） + 职位聚类模块（占1/2） -->
    <div class="grid grid-cols-2 gap-5">
      <!-- 薪资预测模块 -->
      <GlassCard class="p-4">
        <div class="flex items-center gap-2 mb-4">
          <DollarSign class="w-4 h-4 text-theme-primary" />
          <h2 class="text-base font-semibold text-theme-dark">AI 薪资预测</h2>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <!-- 左侧表单 -->
          <div class="space-y-3">
            <h3 class="text-sm font-medium text-theme-dark">填写信息</h3>
            <div class="space-y-3">
              <div class="grid grid-cols-2 gap-3">
                <div>
                  <label class="block text-xs text-secondary-text mb-1">工作经验</label>
                  <select v-model="form.experience" class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary"
                  >
                    <option v-for="opt in experienceOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                  </select>
                </div>
                <div>
                  <label class="block text-xs text-secondary-text mb-1">学历</label>
                  <select v-model="form.education" class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary"
                  >
                    <option v-for="opt in educationOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
                  </select>
                </div>
              </div>

              <div>
                <label class="block text-xs text-secondary-text mb-1">技术栈（多选）</label>
                <div class="flex flex-wrap gap-2">
                  <label
                    v-for="t in techOptions"
                    :key="t"
                    class="px-3 py-1.5 rounded-lg text-xs border cursor-pointer transition-colors"
                    :class="form.tech?.includes(t) ? 'bg-theme-light border-theme-primary text-theme-primary' : 'bg-white/50 border-theme-muted text-secondary-text hover:border-theme-medium'"
                  >
                    <input
                      v-model="form.tech"
                      type="checkbox"
                      :value="t"
                      class="sr-only"
                    />
                    {{ t }}
                  </label>
                </div>
              </div>

              <div>
                <label class="block text-xs text-secondary-text mb-1">目标城市</label>
                <select v-model="form.city" class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary"
                >
                  <option v-for="c in cityOptions" :key="c" :value="c">{{ c }}</option>
                </select>
              </div>

              <GlassButton variant="primary" size="lg" :disabled="predictLoading" @click="handlePredict">
                {{ predictLoading ? '预测中...' : '开始预测' }}
              </GlassButton>
            </div>
            <div v-if="predictError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-3">
              {{ predictError }}
            </div>
          </div>

          <!-- 右侧结果 -->
          <GlassCard v-if="predictResult" class="p-6 flex flex-col items-center justify-center text-center" variant="kpi">
            <div class="text-sm text-secondary-text mb-2">预测薪资范围</div>
            <div class="text-3xl font-bold text-theme-primary tabular-nums"
            >
              ¥{{ (predictResult.predicted_salary.min / 1000).toFixed(1) }}k -
              ¥{{ (predictResult.predicted_salary.max / 1000).toFixed(1) }}k
            </div>
            <div class="text-sm text-secondary-text mt-2">
              期望薪资: ¥{{ (predictResult.predicted_salary.expected / 1000).toFixed(1) }}k
            </div>
            <div class="text-xs text-tertiary-text mt-1">置信度: {{ predictResult.confidence }}%</div>
          </GlassCard>
          <GlassCard v-else class="p-6 flex items-center justify-center text-tertiary-text text-sm">
            填写左侧表单并点击预测
          </GlassCard>
        </div>
      </GlassCard>

      <!-- 职位聚类模块 -->
      <GlassCard class="p-4">
        <div class="flex items-center gap-2 mb-4">
          <Info class="w-4 h-4 text-theme-primary" />
          <h2 class="text-base font-semibold text-theme-dark">职位聚类分析</h2>
        </div>
        <div v-if="clusterLoading" class="flex items-center justify-center py-20 text-secondary-text">
          加载中...
        </div>
        <div v-else-if="clusterError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4">
          {{ clusterError }}
        </div>
        <template v-else-if="clusterData">
          <!-- KPI行 -->
          <div class="grid grid-cols-3 gap-4 mb-4">
            <GlassCard class="p-4" variant="kpi">
              <div class="text-xs text-secondary-text">聚类数量</div>
              <div class="text-2xl font-bold text-theme-primary">{{ clusterData.n_clusters }}</div>
            </GlassCard>
            <GlassCard class="p-4" variant="kpi">
              <div class="text-xs text-secondary-text">数据点数</div>
              <div class="text-2xl font-bold text-theme-primary">{{ clusterData.scatter_data.length }}</div>
            </GlassCard>
            <GlassCard class="p-4" variant="kpi">
              <div class="text-xs text-secondary-text">总职位数</div>
              <div class="text-2xl font-bold text-theme-primary">
                {{ clusterData.clusters.reduce((s, c) => s + c.count, 0) }}
              </div>
            </GlassCard>
          </div>
          <div class="grid grid-cols-3 gap-4">
            <GlassCard class="p-4" variant="strong">
              <div class="text-sm font-semibold text-theme-dark mb-3">聚类散点图</div>
              <VChart :option="clusterScatterOption" style="height: 300px;" autoresize />
            </GlassCard>
            <GlassCard class="p-4 col-span-2">
              <div class="text-sm font-semibold text-theme-dark mb-3">聚类详情</div>
              <div class="space-y-3 max-h-[300px] overflow-y-auto">
                <div
                  v-for="cluster in clusterData.clusters"
                  :key="cluster.cluster_id"
                  class="p-3 rounded-xl bg-white/50 border border-theme-muted"
                >
                  <div class="flex items-center justify-between mb-2">
                    <span class="font-semibold text-theme-dark">聚类 {{ cluster.cluster_id }}</span>
                    <span class="text-xs text-secondary-text">{{ cluster.count }} 个职位</span>
                  </div>
                  <div class="text-sm text-theme-primary font-medium">
                    ¥{{ (cluster.avg_salary/1000).toFixed(1) }}k 平均薪资
                  </div>
                  <div class="text-xs text-secondary-text mt-1">
                    范围: ¥{{ (cluster.salary_range.min/1000).toFixed(0) }}k - ¥{{ (cluster.salary_range.max/1000).toFixed(0) }}k
                  </div>
                  <div class="flex flex-wrap gap-1 mt-2">
                    <span
                      v-for="kw in cluster.top_keywords.slice(0, 4)"
                      :key="kw"
                      class="px-2 py-0.5 text-xs rounded-full bg-theme-light text-theme-primary"
                    >{{ kw }}</span>
                  </div>
                </div>
              </div>
            </GlassCard>
          </div>
        </template>
      </GlassCard>
    </div>

    <!-- 异常检测模块（全宽） -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-2 mb-4">
        <AlertTriangle class="w-4 h-4 text-theme-primary" />
        <h2 class="text-base font-semibold text-theme-dark">异常检测</h2>
      </div>
      <div v-if="anomalyLoading" class="flex items-center justify-center py-20 text-secondary-text">
        加载中...
      </div>
      <div v-else-if="anomalyError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4">
        {{ anomalyError }}
      </div>
      <template v-else-if="anomalyData">
        <div class="grid grid-cols-2 gap-4">
          <GlassCard class="p-4">
            <div class="flex items-center gap-2 mb-3">
              <span class="w-3 h-3 rounded-full bg-red-400"></span>
              <span class="font-semibold text-theme-dark">高薪异常职位</span>
              <span class="text-xs text-secondary-text">(薪资显著高于市场)</span>
            </div>
            <div class="space-y-2 max-h-[400px] overflow-y-auto">
              <div
                v-for="(job, idx) in anomalyData.high"
                :key="idx"
                class="p-3 rounded-xl bg-red-50/50 border border-red-200"
              >
                <div class="font-medium text-theme-dark">{{ job.job_name }}</div>
                <div class="text-sm text-secondary-text">{{ job.company_name }} · {{ job.area }}</div>
                <div class="text-lg font-bold text-red-500 mt-1">
                  ¥{{ (job.salary/1000).toFixed(1) }}k
                </div>
                <div class="text-xs text-red-400/80 mt-1">{{ job.reason }}</div>
              </div>
            </div>
          </GlassCard>
          <GlassCard class="p-4">
            <div class="flex items-center gap-2 mb-3">
              <span class="w-3 h-3 rounded-full bg-blue-400"></span>
              <span class="font-semibold text-theme-dark">低薪异常职位</span>
              <span class="text-xs text-secondary-text">(薪资显著低于市场)</span>
            </div>
            <div class="space-y-2 max-h-[400px] overflow-y-auto">
              <div
                v-for="(job, idx) in anomalyData.low"
                :key="idx"
                class="p-3 rounded-xl bg-blue-50/50 border border-blue-200"
              >
                <div class="font-medium text-theme-dark">{{ job.job_name }}</div>
                <div class="text-sm text-secondary-text">{{ job.company_name }} · {{ job.area }}</div>
                <div class="text-lg font-bold text-blue-500 mt-1">
                  ¥{{ (job.salary/1000).toFixed(1) }}k
                </div>
                <div class="text-xs text-blue-400/80 mt-1">{{ job.reason }}</div>
              </div>
            </div>
          </GlassCard>
        </div>
      </template>
    </GlassCard>

    <!-- 职位推荐模块（全宽） -->
    <GlassCard class="p-4">
      <div class="flex items-center gap-2 mb-4">
        <Search class="w-4 h-4 text-theme-primary" />
        <h2 class="text-base font-semibold text-theme-dark">职位推荐</h2>
      </div>
      <GlassCard class="p-4 mb-4">
        <div class="flex gap-3">
          <input
            v-model="recommendQuery"
            type="text"
            placeholder="输入职位名称或关键词，如: Python 工程师"
            class="flex-1 px-4 py-2.5 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary"
            @keyup.enter="handleRecommend"
          />
          <GlassButton variant="primary" :disabled="recommendLoading" @click="handleRecommend">
            {{ recommendLoading ? '搜索中...' : '搜索' }}
          </GlassButton>
        </div>
      </GlassCard>
      <div v-if="recommendError" class="text-sm text-red-500 bg-red-50/50 border border-red-200 rounded-xl p-4 mb-4">
        {{ recommendError }}
      </div>
      <div class="space-y-3">
        <GlassCard
          v-for="job in recommendData"
          :key="job.job_id"
          class="p-4"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <div class="font-semibold text-theme-dark">{{ job.job_name }}</div>
              <div class="text-sm text-secondary-text mt-1">
                {{ job.company_name }} · {{ job.area }} · {{ job.experience }}
              </div>
              <div class="flex flex-wrap gap-1 mt-2">
                <span
                  v-for="tech in job.tech_keywords"
                  :key="tech"
                  class="px-2 py-0.5 text-xs rounded-full bg-theme-light text-theme-primary"
                >{{ tech }}</span>
              </div>
            </div>
            <div class="text-right">
              <div class="text-lg font-bold text-theme-primary">
                ¥{{ (job.salary/1000).toFixed(1) }}k
              </div>
              <div class="text-xs text-tertiary-text mt-1">
                匹配度: {{ (job.similarity * 100).toFixed(0) }}%
              </div>
            </div>
          </div>
        </GlassCard>
        <div v-if="recommendData.length === 0 && !recommendLoading" class="text-center py-10 text-secondary-text text-sm">
          输入关键词搜索相似职位
        </div>
      </div>
    </GlassCard>
  </div>
</template>
