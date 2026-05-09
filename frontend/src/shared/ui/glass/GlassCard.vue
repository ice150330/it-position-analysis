<script setup lang="ts">
withDefaults(
  defineProps<{
    variant?: 'default' | 'strong' | 'thick' | 'float' | 'kpi'
    hoverEffect?: boolean
  }>(),
  {
    variant: 'thick',
    hoverEffect: true,
  }
)
</script>

<template>
  <div
    :class="[
      variant === 'default' ? 'glass' :
      variant === 'strong' ? 'glass-thick glass-strong' :
      variant === 'thick' ? 'glass-thick' :
      variant === 'float' ? 'glass-float' :
      'glass-thick kpi-card',
      { 'hover': hoverEffect },
    ]"
  >
    <slot />
  </div>
</template>
