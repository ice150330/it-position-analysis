<script setup lang="ts">
import { provide, computed } from 'vue'
import GlassCard from '@/components/GlassCard.vue'
import { GitCompare } from 'lucide-vue-next'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '多维对比'),
  subtitle: computed(() => '城市 · 技术 · 公司 · 并排分析'),
})
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-12">
      <div class="flex flex-col items-center justify-center text-center">
        <div class="w-12 h-12 rounded-2xl flex items-center justify-center mb-4 card-icon-gradient">
          <GitCompare class="w-7 h-7 text-white" stroke-width="2" />
        </div>
        <h2 class="text-xl font-semibold text-theme-dark mb-2">即将上线</h2>
        <p class="text-sm text-secondary-text max-w-md">
          对比工具模块正在开发中，将支持城市对比、技术对比和公司对比等多维度并排分析。
        </p>
      </div>
    </GlassCard>
  </div>
</template>
