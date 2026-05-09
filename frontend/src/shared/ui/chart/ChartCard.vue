<script setup lang="ts">
import type { Component } from 'vue'
import GlassCard from '../glass/GlassCard.vue'

defineProps<{
  title: string
  icon: Component
}>()
</script>

<template>
  <GlassCard class="p-5">
    <div class="flex items-center gap-2 mb-4">
      <component :is="icon" class="w-6 h-6 card-icon-glow" />
      <h3 class="text-base font-bold text-theme-dark">{{ title }}</h3>
    </div>
    <slot />
  </GlassCard>
</template>
