<script setup lang="ts">
import type { Component } from 'vue'

withDefaults(
  defineProps<{
    title: string
    description: string
    icon: Component
    accent?: 'primary' | 'success' | 'warning' | 'info'
  }>(),
  {
    accent: 'primary',
  }
)

const accentMap = {
  primary: 'border-l-theme-primary bg-theme-light/40 dark:bg-theme-light/10',
  success: 'border-l-green-500 bg-green-50/50 dark:bg-green-900/20',
  warning: 'border-l-amber-500 bg-amber-50/50 dark:bg-amber-900/20',
  info: 'border-l-blue-500 bg-blue-50/50 dark:bg-blue-900/20',
}

const iconMap = {
  primary: 'text-theme-primary',
  success: 'text-green-500',
  warning: 'text-amber-500',
  info: 'text-blue-500',
}
</script>

<template>
  <div
    class="rounded-xl border border-theme-muted/60 pl-4 pr-4 py-3 transition-all duration-300 hover:shadow-md hover:-translate-y-0.5"
    :class="accentMap[accent]"
    style="border-left-width: 3px;"
  >
    <div class="flex items-start gap-3">
      <component :is="icon" class="w-4 h-4 mt-0.5 shrink-0" :class="iconMap[accent]" stroke-width="2.5" />
      <div>
        <div class="text-sm font-semibold text-theme-dark">{{ title }}</div>
        <div class="text-xs text-secondary-text mt-0.5 leading-relaxed">{{ description }}</div>
      </div>
    </div>
  </div>
</template>
