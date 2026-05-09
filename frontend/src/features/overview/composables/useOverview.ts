import { ref, computed, watchEffect } from 'vue'
import { loadOverviewData } from '../api'
import { useAppStore } from '@/stores/app'
import type { OverviewData, CitySalary, TechTrend, Job } from '@/shared/types'

export function useOverview() {
  const appStore = useAppStore()

  const overview = ref<OverviewData | null>(null)
  const cityData = ref<CitySalary[]>([])
  const techData = ref<TechTrend[]>([])
  const hotJobs = ref<Job[]>([])
  const loading = ref(true)
  const error = ref<string | null>(null)

  async function load() {
    loading.value = true
    error.value = null
    try {
      const data = await loadOverviewData()
      overview.value = data.overview
      cityData.value = data.cities
      techData.value = data.techTrends
      hotJobs.value = data.hotJobs
      appStore.setKpi({
        totalJobs: data.overview.total_jobs,
        avgSalary: data.overview.avg_salary,
        cityCount: data.overview.city_count,
      })
    } catch (e: any) {
      error.value = e?.message || '加载失败'
    } finally {
      loading.value = false
    }
  }

  watchEffect(() => {
    if (overview.value) {
      appStore.setKpi({
        totalJobs: overview.value.total_jobs,
        avgSalary: overview.value.avg_salary,
        cityCount: overview.value.city_count,
      })
    }
  })

  const kpis = computed(() => [
    { label: '总职位数', value: overview.value?.total_jobs || 0 },
    { label: '平均薪资', value: Math.round(overview.value?.avg_salary || 0) },
    { label: '入驻公司', value: overview.value?.total_companies || 0 },
    { label: '热门城市', value: overview.value?.city_count || 0 },
  ])

  return {
    overview,
    cityData,
    techData,
    hotJobs,
    loading,
    error,
    load,
    kpis,
  }
}
