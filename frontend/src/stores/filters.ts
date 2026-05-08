import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface FilterState {
  city?: string
  experience?: string
  education?: string
  techStack: string[]
  salaryMin?: number
  salaryMax?: number
  companySize?: string
  remoteWork?: boolean
}

export const useFiltersStore = defineStore('filters', () => {
  const filters = ref<FilterState>({
    city: undefined,
    experience: undefined,
    education: undefined,
    techStack: [],
    salaryMin: undefined,
    salaryMax: undefined,
    companySize: undefined,
    remoteWork: undefined,
  })

  function setFilters(next: Partial<FilterState>) {
    filters.value = { ...filters.value, ...next }
  }

  function clearFilters() {
    filters.value = {
      city: undefined,
      experience: undefined,
      education: undefined,
      techStack: [],
      salaryMin: undefined,
      salaryMax: undefined,
      companySize: undefined,
      remoteWork: undefined,
    }
  }

  return {
    filters,
    setFilters,
    clearFilters,
  }
})
