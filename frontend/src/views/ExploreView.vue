<script setup lang="ts">
import { provide, computed } from 'vue'
import GlassCard from '@/components/GlassCard.vue'
import { Compass } from 'lucide-vue-next'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '探索发现'),
  subtitle: computed(() => '公司画像 · 福利洞察 · 远程工作趋势'),
})
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-12">
      <div class="flex flex-col items-center justify-center text-center">
        <div class="w-12 h-12 rounded-2xl flex items-center justify-center mb-4 card-icon-gradient">
          <Compass class="w-7 h-7 text-white" stroke-width="2" />
        </div>
        <h2 class="text-xl font-semibold text-theme-dark mb-2">即将上线</h2>
        <p class="text-sm text-secondary-text max-w-md">
          行业探索模块正在开发中，将提供公司分析、福利分析、领域分析和远程工作趋势等深度洞察。
        </p>
      </div>
    </GlassCard>
  </div>
</template>
