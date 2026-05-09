import type { OverviewData, CitySalary, TechTrend, Job } from '@/shared/types'

export interface OverviewState {
  overview: OverviewData | null
  cityData: CitySalary[]
  techData: TechTrend[]
  hotJobs: Job[]
  loading: boolean
  error: string | null
}
