import { apiV1 } from '@/shared/api/client'
import type { OverviewData, CitySalary, TechTrend, Job, JobsResponse } from '@/shared/types'

export interface OverviewApiResponse {
  overview: OverviewData
  cities: CitySalary[]
  techTrends: TechTrend[]
  hotJobs: Job[]
}

export async function fetchOverview(): Promise<{ data: OverviewData }> {
  const res = await apiV1.instance.get('/analysis/overview')
  return res.data
}

export async function fetchCitySalary(limit = 10): Promise<{ data: { cities: CitySalary[] } }> {
  const res = await apiV1.instance.get(`/analysis/city-salary?limit=${limit}`)
  return res.data
}

export async function fetchTechTrends(limit = 20): Promise<{ data: { keywords: TechTrend[] } }> {
  const res = await apiV1.instance.get(`/analysis/tech-trends?limit=${limit}`)
  return res.data
}

export async function fetchHotJobs(pageSize = 8): Promise<{ data: JobsResponse }> {
  const res = await apiV1.instance.get('/data/jobs', { params: { page_size: pageSize, sort_by: 'date_desc' } })
  return res.data
}

export async function loadOverviewData(): Promise<OverviewApiResponse> {
  const [ov, city, tech, jobs] = await Promise.all([
    fetchOverview(),
    fetchCitySalary(10),
    fetchTechTrends(12),
    fetchHotJobs(8),
  ])

  return {
    overview: ov.data,
    cities: city.data.cities,
    techTrends: tech.data.keywords,
    hotJobs: jobs.data?.jobs || [],
  }
}
