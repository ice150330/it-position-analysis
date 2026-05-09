<script setup lang="ts">
interface TabItem {
  key: string
  label: string
  icon?: unknown
}

defineProps<{
  tabs: TabItem[]
  active: string
}>()

const emit = defineEmits<{
  (e: 'update:active', key: string): void
}>()

function onClick(key: string) {
  emit('update:active', key)
}
</script>

<template>
  <div class="flex items-center justify-center w-full">
    <div class="inline-flex items-center gap-1 p-1 rounded-2xl glass">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 focus-visible:outline-2 focus-visible:outline-theme-primary whitespace-nowrap"
        :class="
          active === tab.key
            ? 'bg-theme-light text-theme-primary shadow-sm'
            : 'text-secondary-text hover:text-primary-text hover:bg-white/50'
        "
        @click="onClick(tab.key)"
      >
        <component :is="tab.icon" v-if="tab.icon" class="w-4 h-4" stroke-width="2" />
        {{ tab.label }}
      </button>
    </div>
  </div>
</template>
