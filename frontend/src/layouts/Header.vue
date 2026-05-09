<script setup lang="ts">
import { computed, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Sun, Moon } from 'lucide-vue-next'
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()
const router = useRouter()
const route = useRoute()
const headerInfo = inject<any>('headerInfo', null)

const pageTitle = computed(() => headerInfo?.title?.value || (route.meta.label as string) || 'IT岗位分析平台')
const pageSubtitle = computed(() => headerInfo?.subtitle?.value || '洞察招聘市场趋势 · 探索薪资分布规律')
</script>

<template>
  <header
    class="fixed top-5 left-1/2 -translate-x-1/2 z-50 w-[80vw] max-w-[1200px]"
  >
    <div
      class="header-glass flex items-center justify-between px-6 h-[72px] shadow-[0_8px_32px_rgba(0,0,0,0.08)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.25)]"
    >
      <!-- Left: Logo + Brand -->
      <div
        class="flex items-center gap-3 cursor-pointer select-none"
        @click="router.push('/')"
      >
        <!-- Logo SVG: chart + magnifier, follows theme color -->
        <svg
          width="32"
          height="32"
          viewBox="0 0 32 32"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <!-- Chart bars -->
          <rect
            x="4"
            y="16"
            width="5"
            height="11"
            rx="1"
            fill="rgba(var(--t-primary-rgb), 0.35)"
          />
          <rect
            x="11"
            y="10"
            width="5"
            height="17"
            rx="1"
            fill="rgba(var(--t-primary-rgb), 0.6)"
          />
          <rect
            x="18"
            y="6"
            width="5"
            height="21"
            rx="1"
            fill="rgba(var(--t-primary-rgb), 0.85)"
          />
          <!-- Magnifier -->
          <circle
            cx="22"
            cy="12"
            r="7"
            stroke="rgb(var(--t-primary-rgb))"
            stroke-width="2"
            fill="none"
          />
          <line
            x1="27"
            y1="17"
            x2="30"
            y2="20"
            stroke="rgb(var(--t-primary-rgb))"
            stroke-width="2.5"
            stroke-linecap="round"
          />
        </svg>
        <span
          class="text-base font-bold whitespace-nowrap"
          :style="{ color: 'var(--t-dark)' }"
        >
          IT岗位分析
        </span>
      </div>

      <!-- Center: Dynamic page info -->
      <div class="flex flex-col items-center gap-0.5">
        <span
          class="text-base font-bold"
          :style="{ color: 'var(--t-dark)' }"
        >
          {{ pageTitle }}
        </span>
        <span class="text-xs text-tertiary-text">{{ pageSubtitle }}</span>
      </div>

      <!-- Right: Dark/Light toggle button -->
      <button
        class="w-10 h-10 flex items-center justify-center rounded-xl transition-all duration-300 hover:scale-110 hover:bg-black/5 dark:hover:bg-white/10 hover:shadow-md"
        :title="themeStore.colorMode === 'light' ? '切换深色模式' : '切换浅色模式'"
        @click="themeStore.toggleColorMode()"
      >
        <Moon
          v-if="themeStore.colorMode === 'light'"
          class="w-5 h-5 text-slate-500"
          stroke-width="1.5"
        />
        <Sun
          v-else
          class="w-5 h-5 text-amber-400"
          stroke-width="1.5"
        />
      </button>
    </div>
  </header>
</template>
