<script setup lang="ts">
withDefaults(
  defineProps<{
    variant?: 'primary' | 'secondary' | 'ghost'
    size?: 'sm' | 'md' | 'lg'
  }>(),
  {
    variant: 'primary',
    size: 'md',
  }
)
</script>

<template>
  <button
    class="inline-flex items-center justify-center rounded-2xl font-semibold transition-all duration-300 focus-visible:outline-2 focus-visible:outline-theme-primary"
    :class="[
      size === 'sm' ? 'px-3 py-1.5 text-xs' : size === 'lg' ? 'px-6 py-3 text-base' : 'px-4 py-2 text-sm',
      variant === 'primary'
        ? 'glass-gaussian text-white shadow-glow hover:shadow-glow-lg'
        : variant === 'secondary'
          ? 'glass-gaussian text-theme-dark hover:bg-theme-soft hover:shadow-glass-hover'
          : 'glass-gaussian text-theme-primary hover:bg-theme-light',
    ]"
  >
    <slot />
  </button>
</template>
