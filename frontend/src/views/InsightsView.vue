<script setup lang="ts">
import { provide, computed } from 'vue'
import GlassCard from '@/components/GlassCard.vue'
import { Brain } from 'lucide-vue-next'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '趋势洞察'),
  subtitle: computed(() => '技术预测 · 职业路径 · 智能匹配'),
})
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-12">
      <div class="flex flex-col items-center justify-center text-center">
        <div class="w-12 h-12 rounded-2xl flex items-center justify-center mb-4 card-icon-gradient">
          <Brain class="w-7 h-7 text-white" stroke-width="2" />
        </div>
        <h2 class="text-xl font-semibold text-theme-dark mb-2">即将上线</h2>
        <p class="text-sm text-secondary-text max-w-md">
          趋势洞察模块正在开发中，将提供技术趋势预测、技能路径规划、职业晋升建议、薪资谈判助手和BERT智能匹配等功能。
        </p>
      </div>
    </GlassCard>
  </div>
</template>
