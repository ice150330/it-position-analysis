import { ref, onMounted, onUnmounted } from 'vue'

export function useAutoScale() {
  const scale = ref(1)

  const update = () => {
    const w = window.innerWidth
    const h = window.innerHeight
    scale.value = Math.min(w / 1920, h / 1080)
  }

  onMounted(() => {
    update()
    window.addEventListener('resize', update)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', update)
  })

  return {
    scale,
    canvasStyle: () => ({
      transform: `translate(-50%, -50%) scale(${scale.value})`,
    }),
  }
}
