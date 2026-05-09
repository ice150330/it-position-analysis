<script setup lang="ts">
import { ref, provide, computed } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import TabBar from '@/shared/ui/tab/TabBar.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  TrendingUp, Map, Sparkles,
} from 'lucide-vue-next'
import type { TechForecast, CareerPathResult, JobMatchResult } from '@/shared/types'
import { getTechForecast, getCareerPath, matchJobs } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '趋势洞察'),
  subtitle: computed(() => '技术预测 · 职业路径 · 智能匹配'),
})

const { theme } = useEchartsTheme()

const activeTab = ref('forecast')

// 技术预测
const forecastData = ref<TechForecast | null>(null)
const forecastLoading = ref(false)
const forecastError = ref('')
const selectedSkill = ref('Python')

const skillOptions = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI/ML', '算法']

// 职业路径
const careerData = ref<CareerPathResult | null>(null)
const careerLoading = ref(false)
const careerForm = ref({
  currentRole: 'Java工程师',
  targetRole: '技术经理',
  yearsExp: 3,
})
const roleOptions = ['Java工程师', 'Python工程师', '前端工程师', '后端工程师', '全栈工程师', '架构师', '技术经理', '技术总监']

// 智能匹配
const matchData = ref<JobMatchResult | null>(null)
const matchLoading = ref(false)
const matchQuery = ref('')

// Tab配置
const tabs = [
  { key: 'forecast', label: '技术预测', icon: TrendingUp },
  { key: 'career', label: '职业路径', icon: Map },
  { key: 'match', label: '智能匹配', icon: Sparkles },
]

// 预测图表配置
const forecastChartOption = computed(() => {
  if (!forecastData.value) return {}
  const historical = forecastData.value.forecasts.filter(f => !f.month.includes('预测'))
  const predictions = forecastData.value.forecasts.filter(f => f.month.includes('预测'))

  return {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 30, bottom: 40 },
    legend: {
      data: ['历史数据', '预测值'],
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    xAxis: {
      type: 'category',
      data: forecastData.value.forecasts.map(f => f.month),
      axisLabel: { color: theme.value.xAxis.axisLabel.color, rotate: 30 },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: theme.value.yAxis.axisLabel.color },
    },
    series: [
      {
        name: '历史数据',
        type: 'line',
        data: historical.map(f => f.predicted_count),
        smooth: true,
        lineStyle: { color: theme.value.color[0], width: 2 },
        itemStyle: { color: theme.value.color[0] },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: theme.value.color[0] },
              { offset: 1, color: theme.value.color[6] },
            ],
          },
        },
      },
      {
        name: '预测值',
        type: 'line',
        data: predictions.map(f => f.predicted_count),
        smooth: true,
        lineStyle: { color: theme.value.color[2], width: 2, type: 'dashed' },
        itemStyle: { color: theme.value.color[2] },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: theme.value.color[2] },
              { offset: 1, color: theme.value.color[6] },
            ],
          },
        },
      },
    ],
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const p = params[0]
        return `${p.axisValue}<br/>职位数: ${p.value[0] ?? p.value}`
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
  try {
    careerData.value = await getCareerPath(
      careerForm.value.currentRole,
      careerForm.value.targetRole,
      careerForm.value.yearsExp
    )
  } catch (err: any) {
    console.error('加载职业路径失败:', err)
  } finally {
    careerLoading.value = false
  }
}

// 加载智能匹配
async function loadMatch() {
  if (!matchQuery.value.trim()) return
  matchLoading.value = true
  try {
    matchData.value = await matchJobs(matchQuery.value, 5)
  } catch (err: any) {
    console.error('智能匹配失败:', err)
  } finally {
    matchLoading.value = false
  }
}

// 加载标签页数据
function onTabChange(tab: string) {
  activeTab.value = tab
  if (tab === 'forecast' && !forecastData.value) loadForecast()
}
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-4">
      <TabBar :tabs="tabs" :active="activeTab" @update:active="onTabChange" />

      <div class="mt-5">
        <!-- 技术预测 -->
        <div v-if="activeTab === 'forecast'" class="space-y-4">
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
                    : 'bg-white/50 text-secondary-text hover:bg-white/80'"
                  @click="selectedSkill = skill; loadForecast()"
                >
                  {{ skill }}
                </button>
              </div>
            </div>
          </GlassCard>

          <div v-if="forecastLoading" class="flex items-center justify-center py-20 text-secondary-text">
            加载中...
          </div>
          <template v-else-if="forecastData">
            <div class="grid grid-cols-3 gap-4">
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">当前热门度</div>
                <div class="text-2xl font-bold text-theme-primary">
                  {{ forecastData.forecasts[forecastData.forecasts.length - 1]?.predicted_count ?? 0 }}
                </div>
                <div class="text-xs text-secondary-text mt-1">个相关职位</div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">预测趋势</div>
                <div class="text-2xl font-bold text-theme-primary">
                  {{ forecastData.forecasts.length > 1 &&
                      forecastData.forecasts[forecastData.forecasts.length - 1].predicted_count >
                      forecastData.forecasts[0].predicted_count ? '↑ 上升' : '↓ 下降' }}
                </div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">置信度</div>
                <div class="text-2xl font-bold text-theme-primary">
                  {{ (forecastData.forecasts[forecastData.forecasts.length - 1]?.confidence * 100).toFixed(0) }}%
                </div>
              </GlassCard>
            </div>

            <ChartCard title="技术趋势预测" :icon="TrendingUp">
              <VChart :option="forecastChartOption" style="height: 350px;" autoresize />
            </ChartCard>

            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">趋势洞察</div>
              <div class="space-y-2">
                <div class="p-3 rounded-xl bg-theme-light/30 border border-theme-muted">
                  <div class="font-medium text-theme-dark">热门技能</div>
                  <div class="text-sm text-secondary-text mt-1">
                    {{ selectedSkill }} 需求持续增长，是目前市场上最热门的技术方向之一
                  </div>
                </div>
                <div class="p-3 rounded-xl bg-theme-light/30 border border-theme-muted">
                  <div class="font-medium text-theme-dark">学习建议</div>
                  <div class="text-sm text-secondary-text mt-1">
                    建议结合 {{ skillOptions.filter(s => s !== selectedSkill)[0] }} 等相关技术，形成技术栈组合优势
                  </div>
                </div>
              </div>
            </GlassCard>
          </template>
        </div>

        <!-- 职业路径 -->
        <div v-else-if="activeTab === 'career'" class="space-y-4">
          <GlassCard class="p-4">
            <div class="grid grid-cols-3 gap-4">
              <div>
                <label class="block text-xs text-secondary-text mb-1">当前职位</label>
                <select
                  v-model="careerForm.currentRole"
                  class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm"
                >
                  <option v-for="role in roleOptions" :key="role" :value="role">{{ role }}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs text-secondary-text mb-1">目标职位</label>
                <select
                  v-model="careerForm.targetRole"
                  class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm"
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
                  class="w-full px-3 py-2 rounded-xl border border-theme-muted bg-white/60 text-sm"
                />
              </div>
            </div>
            <div class="mt-4">
              <GlassButton variant="primary" :disabled="careerLoading" @click="loadCareerPath">
                {{ careerLoading ? '生成中...' : '生成路径' }}
              </GlassButton>
            </div>
          </GlassCard>

          <template v-if="careerData">
            <div class="grid grid-cols-3 gap-4">
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">目标薪资范围</div>
                <div class="text-lg font-bold text-theme-primary">
                  ¥{{ (careerData.estimated_salary_range.min/1000).toFixed(0) }}k - ¥{{ (careerData.estimated_salary_range.max/1000).toFixed(0) }}k
                </div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">预计时间</div>
                <div class="text-lg font-bold text-theme-primary">{{ careerData.estimated_time }}</div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">技能差距</div>
                <div class="text-lg font-bold text-theme-primary">{{ careerData.skill_gaps.length }} 项</div>
              </GlassCard>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <GlassCard class="p-4">
                <div class="text-sm font-semibold text-theme-dark mb-3">技能差距分析</div>
                <div class="space-y-2">
                  <div
                    v-for="skill in careerData.skill_gaps"
                    :key="skill"
                    class="flex items-center gap-2 p-2 rounded-lg bg-red-50/50 border border-red-200"
                  >
                    <span class="w-2 h-2 rounded-full bg-red-400"></span>
                    <span class="text-sm text-theme-dark">{{ skill }}</span>
                  </div>
                </div>
              </GlassCard>
              <GlassCard class="p-4">
                <div class="text-sm font-semibold text-theme-dark mb-3">学习步骤</div>
                <div class="space-y-3 max-h-[300px] overflow-y-auto">
                  <div
                    v-for="step in careerData.steps"
                    :key="step.step"
                    class="flex gap-3"
                  >
                    <div class="flex-shrink-0 w-6 h-6 rounded-full bg-theme-light text-theme-primary flex items-center justify-center text-xs font-bold">
                      {{ step.step }}
                    </div>
                    <div>
                      <div class="font-medium text-theme-dark">{{ step.skill }}</div>
                      <div class="text-xs text-secondary-text">{{ step.action }}</div>
                      <div class="text-xs text-tertiary-text mt-1">{{ step.reason }}</div>
                    </div>
                  </div>
                </div>
              </GlassCard>
            </div>
          </template>
        </div>

        <!-- 智能匹配 -->
        <div v-else-if="activeTab === 'match'" class="space-y-4">
          <GlassCard class="p-4">
            <label class="block text-xs text-secondary-text mb-1">输入职位描述或关键词</label>
            <textarea
              v-model="matchQuery"
              rows="4"
              placeholder="例如: 3年以上Python开发经验，熟悉Django和PostgreSQL，关注微服务和云原生..."
              class="w-full px-4 py-3 rounded-xl border border-theme-muted bg-white/60 text-sm focus:outline-2 focus:outline-theme-primary resize-none"
            ></textarea>
            <div class="mt-3">
              <GlassButton variant="primary" :disabled="matchLoading" @click="loadMatch">
                {{ matchLoading ? '匹配中...' : '智能匹配' }}
              </GlassButton>
            </div>
          </GlassCard>

          <template v-if="matchData">
            <div class="text-sm text-secondary-text mb-2">
              找到 {{ matchData.total }} 个匹配结果 (使用 {{ matchData.model }})
            </div>
            <div class="space-y-3">
              <div
                v-for="(job, idx) in matchData.matches"
                :key="idx"
                <GlassCard class="p-4">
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
                  <div class="text-right">
                    <div v-if="job.salary || job.salary_avg" class="text-lg font-bold text-theme-primary">
                      ¥{{ ((job.salary || job.salary_avg) / 1000).toFixed(1) }}k
                    </div>
                    <div class="mt-2">
                      <span
                        class="px-3 py-1 rounded-full text-xs font-medium"
                        :class="job.similarity >= 0.8
                          ? 'bg-green-100 text-green-600'
                          : job.similarity >= 0.6
                            ? 'bg-yellow-100 text-yellow-600'
                            : 'bg-gray-100 text-gray-600'"
                      >
                        {{ (job.similarity * 100).toFixed(0) }}% 匹配
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </template>
          <div v-else-if="!matchLoading" class="text-center py-10 text-secondary-text text-sm">
            输入职位描述开始智能匹配
          </div>
        </div>
      </div>
    </GlassCard>
  </div>
</template>
