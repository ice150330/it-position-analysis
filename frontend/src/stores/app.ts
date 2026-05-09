import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const isLoading = ref(false)
  const kpiData = ref({
    totalJobs: 0,
    avgSalary: 0,
    cityCount: 0,
  })

  function setLoading(v: boolean) {
    isLoading.value = v
  }

  function setKpi(data: { totalJobs?: number; avgSalary?: number; cityCount?: number }) {
    kpiData.value = { ...kpiData.value, ...data }
  }

  return {
    isLoading,
    kpiData,
    setLoading,
    setKpi,
  }
})
