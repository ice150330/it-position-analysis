<script setup lang="ts">
import type { Component } from 'vue'
import GlassCard from '../glass/GlassCard.vue'

withDefaults(
  defineProps<{
    title: string
    icon: Component
    loading?: boolean
    error?: string | null
    empty?: boolean
  }>(),
  {
    loading: false,
    error: null,
    empty: false,
  }
)
</script>

<template>
  <GlassCard variant="thick" class="p-5">
    <div class="flex items-center gap-2 mb-4">
      <component :is="icon" class="w-6 h-6 card-icon-glow" />
      <h3 class="text-base font-bold text-theme-dark">{{ title }}</h3>
    </div>

    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-3 py-2">
      <div class="h-48 bg-theme-soft/40 rounded-xl animate-pulse" />
      <div class="flex justify-center gap-4">
        <div class="h-2.5 bg-theme-soft/40 rounded animate-pulse w-10" />
        <div class="h-2.5 bg-theme-soft/40 rounded animate-pulse w-10" />
        <div class="h-2.5 bg-theme-soft/40 rounded animate-pulse w-10" />
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="py-10 flex flex-col items-center text-center px-4">
      <div class="text-red-500 text-sm font-medium mb-1">加载失败</div>
      <div class="text-secondary-text text-xs">{{ error }}</div>
    </div>

    <!-- Empty State -->
    <div v-else-if="empty" class="py-10 flex items-center justify-center text-secondary-text text-sm">
      暂无数据
    </div>

    <!-- Content -->
    <slot v-else />
  </GlassCard>
</template>
