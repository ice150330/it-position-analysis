<script setup lang="ts">
import { computed, inject } from 'vue'
import { Sun, Moon } from 'lucide-vue-next'
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()
const headerInfo = inject<any>('headerInfo', null)

const pageTitle = computed(() => headerInfo?.title?.value || 'IT岗位分析平台')
const pageSubtitle = computed(() => headerInfo?.subtitle?.value || '洞察招聘市场趋势 · 探索薪资分布规律')
</script>

<template>
  <header
    class="fixed top-5 left-1/2 -translate-x-1/2 z-50 max-w-[1200px]"
    style="width: calc(100% - 80px);"
  >
    <div class="header-glass flex items-center justify-between px-6 h-[72px]">
      <!-- Left spacer for centering -->
      <div class="w-10" />

      <!-- Dynamic page info – centered -->
      <div class="flex flex-col items-center gap-0.5">
        <span class="text-base font-bold" :style="{ color: 'var(--t-dark)' }">{{ pageTitle }}</span>
        <span class="text-xs text-tertiary-text">{{ pageSubtitle }}</span>
      </div>

      <!-- Dark/Light toggle button -->
      <button
        class="w-10 h-10 flex items-center justify-center rounded-xl transition-colors hover:bg-black/5 dark:hover:bg-white/10"
        :title="themeStore.colorMode === 'light' ? '切换深色模式' : '切换浅色模式'"
        @click="themeStore.toggleColorMode()"
      >
        <Moon v-if="themeStore.colorMode === 'light'" class="w-5 h-5 text-slate-500" stroke-width="1.5" />
        <Sun v-else class="w-5 h-5 text-amber-400" stroke-width="1.5" />
      </button>
    </div>
  </header>
</template>
