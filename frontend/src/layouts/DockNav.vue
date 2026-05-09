<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  LayoutDashboard,
  BarChart3,
  Cpu,
  Compass,
  Brain,
  GitCompare,
} from 'lucide-vue-next'

const route = useRoute()

const icons: Record<string, typeof LayoutDashboard> = {
  LayoutDashboard,
  BarChart3,
  Cpu,
  Compass,
  Brain,
  GitCompare,
}

const items = [
  { name: 'overview', path: '/', label: '概览', icon: 'LayoutDashboard', color: '#4F46E5', colorHover: '#818CF8' },
  { name: 'analytics', path: '/analytics', label: '分析', icon: 'BarChart3', color: '#0D9488', colorHover: '#2DD4BF' },
  { name: 'mining', path: '/mining', label: '挖掘', icon: 'Cpu', color: '#D97706', colorHover: '#F59E0B' },
  { name: 'explore', path: '/explore', label: '探索', icon: 'Compass', color: '#7C3AED', colorHover: '#A78BFA' },
  { name: 'insights', path: '/insights', label: '洞察', icon: 'Brain', color: '#BE185D', colorHover: '#FB7185' },
  { name: 'compare', path: '/compare', label: '对比', icon: 'GitCompare', color: '#0891B2', colorHover: '#22D3EE' },
]

const isActive = (path: string) => route.path === path
</script>

<template>
  <nav class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50 flex justify-center">
    <div class="glass-float flex items-center gap-1.5 px-5 h-[72px] shadow-dock">
      <RouterLink
        v-for="item in items"
        :key="item.name"
        :to="item.path"
        :style="{ '--dock-color': item.color, '--dock-color-hover': item.colorHover }"
        class="group relative flex flex-col items-center justify-center w-[88px] h-[56px] rounded-2xl transition-all duration-300 focus-visible:outline-2 focus-visible:outline-theme-primary"
      >
        <!-- Color bar: grows from center outward -->
        <span
          class="dock-bar"
          :class="{ 'dock-bar-active': isActive(item.path) }"
        />

        <component
          :is="icons[item.icon]"
          class="dock-icon transition-all duration-300 mt-0.5"
          :class="isActive(item.path) ? 'dock-icon-active' : ''"
          stroke-width="1.5"
        />
        <span
          class="text-xs mt-1 font-semibold transition-colors duration-300 dock-label"
          :class="isActive(item.path) ? 'dock-label-active' : ''"
        >
          {{ item.label }}
        </span>
      </RouterLink>
    </div>
  </nav>
</template>

<style scoped>
.dock-bar {
  position: absolute;
  bottom: 4px;
  left: 50%;
  transform: translateX(-50%) scaleX(0.3);
  width: 44px;
  height: 3px;
  background: var(--dock-color);
  border-radius: 2px;
  opacity: 0;
  transition: transform 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94), opacity 0.25s ease-out;
}

.dock-bar-active {
  transform: translateX(-50%) scaleX(1);
  opacity: 1;
}

.group:hover .dock-bar {
  transform: translateX(-50%) scaleX(1);
  opacity: 0.6;
}

.dock-icon {
  width: 22px;
  height: 22px;
  color: var(--text-secondary);
  stroke-width: 1.5;
}

.dock-icon-active {
  color: var(--dock-color);
  stroke-width: 2;
}

.group:hover .dock-icon:not(.dock-icon-active) {
  color: var(--dock-color-hover);
}

.dock-label {
  color: var(--text-tertiary);
}

.dock-label-active {
  color: var(--dock-color);
  font-weight: 700;
}

.group:hover .dock-label:not(.dock-label-active) {
  color: var(--dock-color-hover);
}
</style>
