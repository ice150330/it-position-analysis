<script setup lang="ts">
import { ref, provide, computed } from 'vue'
import GlassCard from '@/components/GlassCard.vue'
import GlassButton from '@/components/GlassButton.vue'
import TabBar from '@/components/TabBar.vue'
import {
  DollarSign, Info, AlertTriangle, Search,
} from 'lucide-vue-next'
import type { MiningPredictResult, MiningFormValues } from '@/types'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '智能挖掘'),
  subtitle: computed(() => 'AI 薪资预测 · 聚类分析 · 异常检测'),
})

const predictResult = ref<MiningPredictResult | null>(null)
const predictLoading = ref(false)
const activeTab = ref('predict')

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
  try {
    const res = await fetch('/api/v1/mining/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        experience: form.value.experience,
        education: (form.value.education ?? 0) + 1,
        tech_stack: form.value.tech || [],
        city: form.value.city,
      }),
      signal: AbortSignal.timeout(30000),
    })
    const data = await res.json()
    if (data.success) predictResult.value = data.data
  } finally {
    predictLoading.value = false
  }
}

const tabs = [
  { key: 'predict', label: '薪资预测', icon: DollarSign },
  { key: 'cluster', label: '职位聚类', icon: Info },
  { key: 'anomaly', label: '异常检测', icon: AlertTriangle },
  { key: 'recommend', label: '职位推荐', icon: Search },
  { key: 'insights', label: '智能洞察', icon: Info },
]
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-4">
      <TabBar :tabs="tabs" v-model:active="activeTab" />

      <div class="mt-5">
        <!-- 薪资预测 -->
        <div v-if="activeTab === 'predict'" class="grid grid-cols-2 gap-6">
          <div class="space-y-4">
            <h3 class="text-base font-semibold text-theme-dark">AI 薪资预测器</h3>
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
          </div>

          <GlassCard v-if="predictResult" class="p-6 flex flex-col items-center justify-center text-center" kpi>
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

        <!-- Placeholders -->
        <div v-else class="flex flex-col items-center justify-center py-20 text-tertiary-text"
        >
          <div class="w-16 h-16 rounded-2xl flex items-center justify-center mb-4 card-icon-gradient opacity-50">
            <component :is="tabs.find(t => t.key === activeTab)?.icon" class="w-8 h-8 text-white" stroke-width="2" />
          </div>
          <p class="text-sm">该功能模块正在完善中</p>
        </div>
      </div>
    </GlassCard>
  </div>
</template>
