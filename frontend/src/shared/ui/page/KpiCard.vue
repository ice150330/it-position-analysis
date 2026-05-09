<script setup lang="ts">
import type { Component } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import { ArrowUpRight, ArrowDownRight, Minus } from 'lucide-vue-next'

withDefaults(
  defineProps<{
    label: string
    value: string | number
    prefix?: string
    suffix?: string
    icon: Component
    trend?: number // positive = up, negative = down, 0 = neutral
    trendLabel?: string
    accent?: 'primary' | 'accent1' | 'accent2' | 'accent3'
  }>(),
  {
    prefix: '',
    suffix: '',
    trend: undefined,
    trendLabel: '',
    accent: 'primary',
  }
)

function accentClass(accent: string) {
  if (accent === 'primary') return 'card-icon-gradient text-white'
  if (accent === 'accent1') return 'bg-gradient-to-br from-indigo-400 to-violet-400 text-white'
  if (accent === 'accent2') return 'bg-gradient-to-br from-teal-400 to-cyan-400 text-white'
  return 'bg-gradient-to-br from-rose-400 to-orange-400 text-white'
}
</script>

<template>
  <GlassCard variant="kpi" class="p-5 transition-all duration-300 hover:-translate-y-1 hover:shadow-lg">
    <div class="flex items-center gap-4">
      <div
        class="w-12 h-12 rounded-2xl flex items-center justify-center shrink-0"
        :class="accentClass(accent)"
      >
        <component :is="icon" class="w-6 h-6" stroke-width="2" />
      </div>
      <div class="flex-1 min-w-0">
        <div class="text-sm text-tertiary-text font-medium">{{ label }}</div>
        <div class="text-[22px] font-bold tabular-nums text-theme-dark mt-0.5 flex items-center gap-2">
          <span v-if="prefix" class="text-sm font-normal text-tertiary-text">{{ prefix }}</span>
          <span>{{ value }}</span>
          <span v-if="suffix" class="text-sm font-normal text-tertiary-text">{{ suffix }}</span>
        </div>
        <div v-if="trend !== undefined" class="flex items-center gap-1 mt-1">
          <span
            class="inline-flex items-center gap-0.5 text-xs font-medium px-1.5 py-0.5 rounded-md"
            :class="trend > 0
              ? 'bg-green-100 text-green-600 dark:bg-green-900/30 dark:text-green-400'
              : trend < 0
                ? 'bg-red-100 text-red-600 dark:bg-red-900/30 dark:text-red-400'
                : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400'"
          >
            <ArrowUpRight v-if="trend > 0" class="w-3 h-3" />
            <ArrowDownRight v-else-if="trend < 0" class="w-3 h-3" />
            <Minus v-else class="w-3 h-3" />
            {{ Math.abs(trend) }}%
          </span>
          <span v-if="trendLabel" class="text-xs text-tertiary-text">{{ trendLabel }}</span>
        </div>
      </div>
    </div>
  </GlassCard>
</template>
