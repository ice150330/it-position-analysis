<script setup lang="ts">
import type { Component } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'

withDefaults(
  defineProps<{
    title: string
    subtitle: string
    icon: Component
    updateTime?: string
  }>(),
  {
    updateTime: '',
  }
)
</script>

<template>
  <GlassCard class="p-5 mb-5">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-3">
        <component :is="icon" class="w-6 h-6 text-theme-primary" stroke-width="2" />
        <div>
          <h1 class="text-lg font-bold text-theme-dark">{{ title }}</h1>
          <p class="text-xs text-tertiary-text">{{ subtitle }}</p>
        </div>
      </div>
      <div class="flex items-center gap-3">
        <span v-if="updateTime" class="text-xs text-tertiary-text">{{ updateTime }}</span>
        <slot name="actions" />
      </div>
    </div>
  </GlassCard>
</template>
