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
  TrendingUp, Map, Sparkles, AlertCircle,
  Lightbulb, BookOpen, Clock, Target,
  ArrowRight, Zap, CheckCircle2,
} from 'lucide-vue-next'
import type { TechForecast, CareerPathResult, JobMatchResult } from '@/shared/types'
import { getTechForecast, getCareerPath, matchJobs } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '趋势洞察'),
  subtitle: computed(() => '技术预测 · 职业路径 · 智能匹配'),
})

const { theme } = useEchartsTheme()

// 页面级错误
const pageErrors = computed(() => {
  const errs: string[] = []
  if (forecastError.value) errs.push(forecastError.value)
  if (careerError.value) errs.push(careerError.value)
  if (matchError.value) errs.push(matchError.value)
  return errs
})

// 技术预测
const forecastData = ref<TechForecast | null>(null)
const forecastLoading = ref(false)
const forecastError = ref('')
const selectedSkill = ref('Python')

const skillOptions = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI/ML', '算法']

// 相关技术推荐（模拟数据）
const relatedSkills = computed(() => {
  const map: Record<string, string[]> = {
    Python: ['Django', 'FastAPI', 'Pandas', 'NumPy', 'TensorFlow'],
    Java: ['Spring Boot', 'MyBatis', 'Redis', 'Kafka', 'Microservices'],
    Go: ['Gin', 'GORM', 'gRPC', 'Docker', 'Kubernetes'],
    Vue: ['TypeScript', 'Pinia', 'Vite', 'TailwindCSS', 'Nuxt'],
    React: ['Next.js', 'Redux', 'TypeScript', 'GraphQL', 'Styled Components'],
    大数据: ['Spark', 'Hadoop', 'Flink', 'Hive', 'Kafka'],
    'AI/ML': ['PyTorch', 'Scikit-learn', 'OpenCV', 'NLP', 'LLM'],
    算法: ['LeetCode', '数据结构', '动态规划', '图论', '机器学习'],
  }
  return map[selectedSkill.value] || []
})

// 职业路径
const careerData = ref<CareerPathResult | null>(null)
const careerLoading = ref(false)
const careerError = ref('')
const careerForm = ref({
  currentRole: 'Java工程师',
  targetRole: '技术经理',
  yearsExp: 3,
})
const roleOptions = ['Java工程师', 'Python工程师', '前端工程师', '后端工程师', '全栈工程师', '架构师', '技术经理', '技术总监']

// 智能匹配
const matchData = ref<JobMatchResult | null>(null)
const matchLoading = ref(false)
const matchError = ref('')
const matchQuery = ref('')

// 预测图表配置
const forecastChartOption = computed(() => {
  if (!forecastData.value) return {}
  const all = forecastData.value.forecasts
  const historical = all.filter(f => !f.month.includes('预测'))
  const predictions = all.filter(f => f.month.includes('预测'))
  const splitIndex = historical.length - 1

  // Build prediction interval (±15%)
  const upperData = all.map((f, i) =>
    f.month.includes('预测') ? Math.round(f.predicted_count * 1.15) : null
  )
  const lowerData = all.map((f, i) =>
    f.month.includes('预测') ? Math.round(f.predicted_count * 0.85) : null
  )
  const histData = all.map((f, i) =>
    !f.month.includes('预测') ? f.predicted_count : null
  )
  const predData = all.map((f, i) =>
    f.month.includes('预测') ? f.predicted_count : null
  )

  return {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 40, bottom: 50 },
    legend: {
      data: ['历史数据', '预测值', '预测区间'],
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    xAxis: {
      type: 'category' as const,
      data: all.map(f => f.month),
      axisLabel: { color: theme.value.xAxis.axisLabel.color, rotate: 30 },
      boundaryGap: false,
      splitLine: { show: true, lineStyle: { color: theme.value.grid.borderColor, type: 'dashed' as const } },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: theme.value.yAxis.axisLabel.color },
      splitLine: { lineStyle: { color: theme.value.grid.borderColor } },
    },
    series: [
      {
        name: '预测区间',
        type: 'line' as const,
        data: upperData,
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
        name: '预测区间',
        type: 'line' as const,
        data: lowerData,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: theme.value.color[3], width: 1, type: 'dashed' as const },
        z: 1,
      },
      {
        name: '历史数据',
        type: 'line' as const,
        data: histData,
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: theme.value.color[0], width: 3 },
        itemStyle: { color: theme.value.color[0], borderColor: theme.value.isDark ? 'var(--bg-base)' : '#fff', borderWidth: 2 },
        areaStyle: {
          color: {
            type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: theme.value.color[0] },
              { offset: 1, color: theme.value.color[6] },
            ],
          },
        },
        markLine: {
          silent: true,
          symbol: 'none',
          lineStyle: { color: theme.value.color[2], width: 2, type: 'dashed' as const },
          label: {
            show: true,
            formatter: '历史/预测分界',
            color: theme.value.textStyle.color,
            position: 'insideEndTop',
          },
          data: [
            { xAxis: splitIndex },
          ],
        },
        z: 2,
      },
      {
        name: '预测值',
        type: 'line' as const,
        data: predData,
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: theme.value.color[2], width: 3, type: 'dashed' as const },
        itemStyle: { color: theme.value.color[2], borderColor: theme.value.isDark ? 'var(--bg-base)' : '#fff', borderWidth: 2 },
        areaStyle: {
          color: {
            type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: theme.value.color[2] },
              { offset: 1, color: theme.value.color[6] },
            ],
          },
        },
        z: 2,
      },
    ],
    tooltip: {
      trigger: 'axis' as const,
      backgroundColor: theme.value.tooltip.backgroundColor,
      borderColor: theme.value.tooltip.borderColor,
      textStyle: { color: theme.value.tooltip.textStyle.color },
      formatter: (params: any) => {
        const p = params.find((x: any) => x.value != null) || params[0]
        if (!p) return ''
        return `${p.axisValue}<br/>职位数: ${p.value}`
      },
    },
  }
})

// 加载预测数据
async function loadForecast() {
  forecastLoading.value = true
  forecastError.value = ''
  try {
    forecastData.value = await getTechForecast(selectedSkill.value, 6)
  } catch (err: any) {
    forecastError.value = err?.message || '加载预测数据失败'
    console.error('加载预测数据失败:', err)
  } finally {
    forecastLoading.value = false
  }
}

// 加载职业路径
async function loadCareerPath() {
  careerLoading.value = true
  careerError.value = ''
  try {
    careerData.value = await getCareerPath(
      careerForm.value.currentRole,
      careerForm.value.targetRole,
      careerForm.value.yearsExp
    )
  } catch (err: any) {
    careerError.value = err?.message || '加载职业路径失败'
    console.error('加载职业路径失败:', err)
  } finally {
    careerLoading.value = false
  }
}

// 加载智能匹配
async function loadMatch() {
  if (!matchQuery.value.trim()) return
  matchLoading.value = true
  matchError.value = ''
  try {
    matchData.value = await matchJobs(matchQuery.value, 5)
  } catch (err: any) {
    matchError.value = err?.message || '智能匹配失败'
    console.error('智能匹配失败:', err)
  } finally {
    matchLoading.value = false
  }
}

onMounted(() => {
  loadForecast()
})
</script>

<template>
  <div class="space-y-8">
    <!-- Page Header -->
    <PageHeader
      title="趋势洞察"
      subtitle="技术预测 · 职业路径 · 智能匹配"
      :icon="Sparkles"
    />

    <!-- 页面级错误 Banner -->
    <div
      v-if="pageErrors.length > 0"
      class="rounded-2xl bg-red-50/80 border border-red-200 p-4 space-y-2"
    >
      <div class="flex items-center gap-2 text-red-600 font-semibold">
        <AlertCircle class="w-5 h-5" />
        <span>部分模块加载异常</span>
      </div>
      <div v-for="(err, idx) in pageErrors" :key="idx" class="text-sm text-red-500 pl-7">
        {{ err }}
      </div>
    </div>

    <!-- ===== 技术预测模块 ===== -->
    <section class="space-y-4">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-theme-light flex items-center justify-center">
          <TrendingUp class="w-5 h-5 text-theme-primary" />
        </div>
        <div>
          <h2 class="text-lg font-bold text-theme-dark">技术预测</h2>
          <p class="text-xs text-secondary-text">基于历史数据预测技术趋势</p>
        </div>
      </div>

      <!-- 技能选择 -->
      <GlassCard class="p-4">
        <div class="flex items-center gap-4">
          <label class="text-sm text-secondary-text">选择技能:</label>
          <div class="flex flex-wrap gap-2">
            <button
              v-for="skill in skillOptions"
              :key="skill"
              class="px-4 py-2 rounded-xl text-sm transition-colors"
              :class="selectedSkill === skill
                ? 'bg-theme-light text-theme-primary font-medium'
                : 'bg-white/50 text-secondary-text hover:bg-white/80 dark:bg-slate-800/50'"
              @click="selectedSkill = skill; loadForecast()"
            >
              {{ skill }}
            </button>
          </div>
        </div>
      </GlassCard>

      <!-- Loading -->
      <div v-if="forecastLoading" class="flex items-center justify-center py-20 text-secondary-text">
        加载中...
      </div>

      <!-- Error -->
      <div
        v-else-if="forecastError"
        class="rounded-2xl bg-red-50/80 border border-red-200 p-6 text-center"
      >
        <div class="text-red-500 text-sm font-medium mb-1">加载失败</div>
        <div class="text-secondary-text text-xs">{{ forecastError }}</div>
        <GlassButton variant="primary" size="sm" class="mt-3" @click="loadForecast">
          重试
        </GlassButton>
      </div>

      <!-- Content -->
      <template v-else-if="forecastData">
        <div class="grid grid-cols-3 gap-4">
          <KpiCard
            label="当前热门度"
            :value="forecastData.forecasts[forecastData.forecasts.length - 1]?.predicted_count ?? 0"
            suffix="个相关职位"
            :icon="TrendingUp"
            :trend="forecastData.forecasts.length > 1
              ? Math.round((forecastData.forecasts[forecastData.forecasts.length - 1].predicted_count - forecastData.forecasts[0].predicted_count)
                / forecastData.forecasts[0].predicted_count * 100)
              : 0"
            trend-label="趋势"
          />
          <KpiCard
            label="预测趋势"
            :value="forecastData.forecasts.length > 1 &&
              forecastData.forecasts[forecastData.forecasts.length - 1].predicted_count >
              forecastData.forecasts[0].predicted_count ? '↑ 上升' : '↓ 下降'"
            :icon="Zap"
          />
          <KpiCard
            label="置信度"
            :value="`${(forecastData.forecasts[forecastData.forecasts.length - 1]?.confidence * 100).toFixed(0)}%`"
            :icon="Target"
            :trend="Math.round((forecastData.forecasts[forecastData.forecasts.length - 1]?.confidence || 0) * 100)"
            trend-label="可信度"
          />
        </div>

        <ChartCard title="技术趋势预测" :icon="TrendingUp">
          <VChart :option="forecastChartOption" style="height: 350px;" autoresize />
        </ChartCard>

        <!-- 相关技术推荐卡片 -->
        <GlassCard class="p-4">
          <div class="text-sm font-semibold text-theme-dark mb-3 flex items-center gap-2">
            <BookOpen class="w-4 h-4 text-theme-primary" />
            {{ selectedSkill }} 相关技术推荐
          </div>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="skill in relatedSkills"
              :key="skill"
              class="px-4 py-2 rounded-xl text-sm font-medium bg-theme-light text-theme-primary border border-theme-muted/40 transition-all duration-200 hover:scale-105 hover:shadow-md cursor-default"
            >
              {{ skill }}
            </span>
          </div>
        </GlassCard>

        <GlassCard class="p-4">
          <div class="text-sm font-semibold text-theme-dark mb-3">趋势洞察</div>
          <div class="space-y-2">
            <InsightCard
              title="热门技能"
              :description="`${selectedSkill} 需求持续增长，是目前市场上最热门的技术方向之一`"
              :icon="Lightbulb"
              accent="success"
            />
            <InsightCard
              title="学习建议"
              :description="`建议结合 ${skillOptions.filter(s => s !== selectedSkill)[0]} 等相关技术，形成技术栈组合优势`"
              :icon="Lightbulb"
              accent="info"
            />
          </div>
        </GlassCard>
      </template>
    </section>

    <!-- 分割线 -->
    <div class="border-t border-theme-muted/50" />

    <!-- ===== 职业路径模块 ===== -->
    <section class="space-y-4">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-theme-light flex items-center justify-center">
          <Map class="w-5 h-5 text-theme-primary" />
        </div>
        <div>
          <h2 class="text-lg font-bold text-theme-dark">职业路径</h2>
          <p class="text-xs text-secondary-text">规划从技术到管理的成长路径</p>
        </div>
      </div>

      <!-- 表单 -->
      <GlassCard class="p-4">
        <div class="grid grid-cols-3 gap-4">
          <div>
            <label class="block text-xs text-secondary-text mb-1">当前职位</label>
            <select
              v-model="careerForm.currentRole"
              class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm dark:bg-slate-800/60"
            >
              <option v-for="role in roleOptions" :key="role" :value="role">{{ role }}</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-secondary-text mb-1">目标职位</label>
            <select
              v-model="careerForm.targetRole"
              class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm dark:bg-slate-800/60"
            >
              <option v-for="role in roleOptions" :key="role" :value="role">{{ role }}</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-secondary-text mb-1">工作年限</label>
            <input
              v-model.number="careerForm.yearsExp"
              type="number"
              min="0"
              max="30"
              class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm dark:bg-slate-800/60"
            />
          </div>
        </div>
        <div class="mt-4">
          <GlassButton variant="primary" :disabled="careerLoading" @click="loadCareerPath">
            {{ careerLoading ? '生成中...' : '生成路径' }}
          </GlassButton>
        </div>
      </GlassCard>

      <!-- Error -->
      <div
        v-if="careerError"
        class="rounded-2xl bg-red-50/80 border border-red-200 p-6 text-center"
      >
        <div class="text-red-500 text-sm font-medium mb-1">加载失败</div>
        <div class="text-secondary-text text-xs">{{ careerError }}</div>
        <GlassButton variant="primary" size="sm" class="mt-3" @click="loadCareerPath">
          重试
        </GlassButton>
      </div>

      <!-- Content -->
      <template v-if="careerData">
        <div class="grid grid-cols-3 gap-4">
          <KpiCard
            label="目标薪资范围"
            :value="`¥${(careerData.estimated_salary_range.min/1000).toFixed(0)}k - ¥${(careerData.estimated_salary_range.max/1000).toFixed(0)}k`"
            :icon="DollarSign"
          />
          <KpiCard
            label="预计时间"
            :value="careerData.estimated_time"
            :icon="Clock"
          />
          <KpiCard
            label="技能差距"
            :value="`${careerData.skill_gaps.length} 项`"
            :icon="Target"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">技能差距分析</div>
            <div class="space-y-2">
              <div
                v-for="skill in careerData.skill_gaps"
                :key="skill"
                class="flex items-center gap-2 p-2 rounded-lg bg-red-50/50 border border-red-200 dark:bg-red-900/20 dark:border-red-800/40"
              >
                <span class="w-2 h-2 rounded-full bg-red-400"></span>
                <span class="text-sm text-theme-dark">{{ skill }}</span>
              </div>
            </div>
          </GlassCard>
          <GlassCard class="p-4">
            <div class="text-sm font-semibold text-theme-dark mb-3">成长时间轴</div>
            <div class="space-y-4 max-h-[300px] overflow-y-auto">
              <div
                v-for="(step, idx) in careerData.steps"
                :key="step.step"
                class="flex gap-4 relative"
              >
                <!-- Timeline line -->
                <div v-if="idx < careerData.steps.length - 1" class="absolute left-3 top-8 bottom-0 w-0.5 bg-theme-muted/40" />
                <div class="flex-shrink-0 w-6 h-6 rounded-full bg-theme-light text-theme-primary flex items-center justify-center text-xs font-bold z-10">
                  {{ step.step }}
                </div>
                <div class="pb-2 flex-1">
                  <div class="flex items-center gap-2">
                    <div class="font-medium text-theme-dark">{{ step.skill }}</div>
                    <ArrowRight v-if="idx < careerData.steps.length - 1" class="w-3 h-3 text-theme-muted" />
                  </div>
                  <div class="text-xs text-secondary-text mt-0.5">{{ step.action }}</div>
                  <div class="text-xs text-tertiary-text mt-1">{{ step.reason }}</div>
                </div>
              </div>
            </div>
          </GlassCard>
        </div>
      </template>
    </section>

    <!-- 分割线 -->
    <div class="border-t border-theme-muted/50" />

    <!-- ===== 智能匹配模块 ===== -->
    <section class="space-y-4">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-theme-light flex items-center justify-center">
          <Sparkles class="w-5 h-5 text-theme-primary" />
        </div>
        <div>
          <h2 class="text-lg font-bold text-theme-dark">智能匹配</h2>
          <p class="text-xs text-secondary-text">基于语义分析的职位智能推荐</p>
        </div>
      </div>

      <!-- 输入卡片 -->
      <GlassCard class="p-4">
        <label class="block text-xs text-secondary-text mb-1">输入职位描述或关键词</label>
        <textarea
          v-model="matchQuery"
          rows="4"
          placeholder="例如: 3年以上Python开发经验，熟悉Django和PostgreSQL，关注微服务和云原生..."
          class="w-full px-4 py-3 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary resize-none dark:bg-slate-800/60"
        ></textarea>
        <div class="mt-3">
          <GlassButton variant="primary" :disabled="matchLoading" @click="loadMatch">
            {{ matchLoading ? '匹配中...' : '智能匹配' }}
          </GlassButton>
        </div>
      </GlassCard>

      <!-- Error -->
      <div
        v-if="matchError"
        class="rounded-2xl bg-red-50/80 border border-red-200 p-6 text-center"
      >
        <div class="text-red-500 text-sm font-medium mb-1">匹配失败</div>
        <div class="text-secondary-text text-xs">{{ matchError }}</div>
      </div>

      <!-- Content -->
      <template v-if="matchData">
        <div class="text-sm text-secondary-text">
          找到 {{ matchData.total }} 个匹配结果 (使用 {{ matchData.model }})
        </div>
        <div class="space-y-3">
          <GlassCard
            v-for="(job, idx) in matchData.matches"
            :key="idx"
            class="p-4"
          >
            <div class="flex items-start justify-between">
              <div class="flex-1">
                <div class="font-semibold text-theme-dark">{{ job.job_name }}</div>
                <div class="text-sm text-secondary-text mt-1">
                  {{ job.company_name || '未知公司' }}
                  <span v-if="job.area"> · {{ job.area }}</span>
                </div>
                <div class="flex flex-wrap gap-1 mt-2">
                  <span
                    v-for="tech in (job.tech_keywords || [])"
                    :key="tech"
                    class="px-2 py-0.5 text-xs rounded-full bg-theme-light text-theme-primary"
                  >{{ tech }}</span>
                </div>
              </div>
              <div class="text-right w-36">
                <div v-if="job.salary || job.salary_avg" class="text-lg font-bold text-theme-primary">
                  ¥{{ ((job.salary || job.salary_avg) / 1000).toFixed(1) }}k
                </div>
                <!-- 匹配度进度条 -->
                <div class="mt-2">
                  <div class="flex items-center justify-between text-xs mb-1">
                    <span class="text-secondary-text">匹配度</span>
                    <span
                      class="font-semibold"
                      :class="job.similarity >= 0.8 ? 'text-green-500' : job.similarity >= 0.6 ? 'text-amber-500' : 'text-secondary-text'"
                    >
                      {{ (job.similarity * 100).toFixed(0) }}%
                    </span>
                  </div>
                  <div class="w-full h-1.5 rounded-full bg-theme-muted/30 overflow-hidden">
                    <div
                      class="h-full rounded-full transition-all duration-700 ease-out"
                      :class="job.similarity >= 0.8 ? 'bg-green-500' : job.similarity >= 0.6 ? 'bg-amber-500' : 'bg-theme-medium'"
                      :style="{ width: `${job.similarity * 100}%` }"
                    />
                  </div>
                </div>
              </div>
            </div>
          </GlassCard>
        </div>
      </template>

      <div v-else-if="!matchLoading && !matchError" class="text-center py-10 text-secondary-text text-sm">
        输入职位描述开始智能匹配
      </div>
    </section>
  </div>
</template>
