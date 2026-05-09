<script setup lang="ts">
withDefaults(
  defineProps<{
    strong?: boolean
    hoverEffect?: boolean
    kpi?: boolean
  }>(),
  {
    strong: false,
    hoverEffect: true,
    kpi: false,
  }
)
</script>

<template>
  <div
    class="glass-thick"
    :class="{
      'glass-strong': strong,
      'hover': hoverEffect,
      'kpi-card': kpi,
    }"
  >
    <slot />
  </div>
</template>
