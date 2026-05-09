<script setup lang="ts">
import { computed } from 'vue'
import { useThemeStore } from '@/stores/theme'
import Header from '@/layouts/Header.vue'
import DockNav from '@/layouts/DockNav.vue'

const themeStore = useThemeStore()
const currentTheme = computed(() => themeStore.currentTheme)
</script>

<template>
  <div id="app" :data-theme="currentTheme" :data-color-mode="themeStore.colorMode">
    <!-- Twinkling starfield background -->
    <div class="starfield" />

    <div class="canvas pt-[100px]">
      <!-- Top decorative blur orb – provides background color for Header backdrop-filter to blur -->
      <div
        class="fixed top-[-80px] left-1/2 -translate-x-1/2 w-[70vw] h-[200px] rounded-full opacity-30 pointer-events-none z-0"
        style="background: radial-gradient(ellipse, rgba(var(--t-primary-rgb), 0.25), transparent 70%); filter: blur(60px);"
      />
      <Header />
      <main class="content">
        <div class="w-[80vw] max-w-[1400px] mx-auto">
          <RouterView v-slot="{ Component }">
            <Transition name="page" mode="out-in">
              <component :is="Component" />
            </Transition>
          </RouterView>
        </div>
      </main>
      <DockNav />
    </div>
  </div>
</template>
