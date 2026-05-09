<script setup lang="ts">
import { ref, provide, computed } from 'vue'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'
import GlassButton from '@/shared/ui/glass/GlassButton.vue'
import TabBar from '@/shared/ui/tab/TabBar.vue'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import { useEchartsTheme } from '@/shared/composables/useEchartsTheme'
import {
  MapPin, Code2, Building2,
} from 'lucide-vue-next'
import type { CityAnalytics, TechTrend, SkillCombination, CompanyItem } from '@/shared/types'
import { getCityAnalytics, getTechTrends, getSkillCombinations, getCompanies } from '@/shared/api'

// Add page-specific header content
provide('headerInfo', {
  title: computed(() => '多维对比'),
  subtitle: computed(() => '城市 · 技术 · 公司 · 并排分析'),
})

const { theme } = useEchartsTheme()

const activeTab = ref('city')

// 城市对比数据
const cityData = ref<CityAnalytics | null>(null)
const cityLoading = ref(false)
const selectedCities = ref(['北京', '上海', '深圳', '杭州'])

// 技术对比数据
const techTrends = ref<TechTrend[]>([])
const skillCombinations = ref<SkillCombination[]>([])
const techLoading = ref(false)
const selectedTechs = ref(['Python', 'Java', 'Go', 'Vue'])

// 公司对比数据
const companies = ref<CompanyItem[]>([])
const companyLoading = ref(false)
const selectedCompanies = ref<string[]>([])

// Tab配置
const tabs = [
  { key: 'city', label: '城市对比', icon: MapPin },
  { key: 'tech', label: '技术对比', icon: Code2 },
  { key: 'company', label: '公司对比', icon: Building2 },
]

// 城市对比柱状图
const cityCompareOption = computed(() => {
  if (!cityData.value) return {}
  const cities = selectedCities.value
  const cityItems = cityData.value.cities.filter(c => cities.includes(c.city))

  return {
    backgroundColor: 'transparent',
    legend: {
      data: cities,
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    grid: { left: 60, right: 30, top: 40, bottom: 40 },
    xAxis: {
      type: 'category',
      data: ['平均薪资', '最低薪资', '最高薪资'],
      axisLabel: { color: theme.value.xAxis.axisLabel.color },
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: theme.value.yAxis.axisLabel.color,
        formatter: (v: number) => `¥${(v/1000).toFixed(0)}k`,
      },
    },
    series: cities.map((city, idx) => {
      const item = cityItems.find(c => c.city === city)
      return {
        name: city,
        type: 'bar',
        data: [
          item?.avg_salary || 0,
          item?.min_salary || 0,
          item?.max_salary || 0,
        ],
        itemStyle: { color: theme.value.color[idx % 7] },
        barGap: '5%',
      }
    }),
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        let result = params[0].axisValue + '<br/>'
        params.forEach((p: any) => {
          result += `${p.seriesName}: ¥${(p.value/1000).toFixed(1)}k<br/>`
        })
        return result
      },
    },
  }
})

// 技术对比柱状图
const techCompareOption = computed(() => {
  if (!techTrends.value.length) return {}
  const techs = selectedTechs.value
  const items = techTrends.value.filter(t => techs.includes(t.keyword))

  return {
    backgroundColor: 'transparent',
    legend: {
      data: techs,
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    grid: { left: 60, right: 30, top: 40, bottom: 60 },
    xAxis: {
      type: 'category',
      data: items.map(t => t.keyword),
      axisLabel: { color: theme.value.xAxis.axisLabel.color, rotate: 20 },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: theme.value.yAxis.axisLabel.color },
    },
    series: [
      {
        name: '职位数',
        type: 'bar',
        data: items.map((t, idx) => ({
          value: t.count,
          itemStyle: { color: theme.value.color[idx % 7] },
        })),
        barGap: '10%',
      },
      {
        name: '平均薪资(k)',
        type: 'bar',
        data: items.map((t, idx) => ({
          value: t.avg_salary ? Math.round(t.avg_salary / 1000) : 0,
          itemStyle: { color: theme.value.color[(idx + 2) % 7] },
        })),
      },
    ],
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const item = params[0]
        const salaryItem = params.find((p: any) => p.seriesName === '平均薪资(k)')
        return `${item.axisValue}<br/>职位数: ${item.value}<br/>平均薪资: ¥${salaryItem?.value || 0}k`
      },
    },
  }
})

// 公司对比雷达图
const companyRadarOption = computed(() => {
  if (!companies.value.length) return {}
  const selected = companies.value.filter(c => selectedCompanies.value.includes(c.name))
  if (selected.length === 0) return {}

  const maxSalary = Math.max(...selected.map(c => c.avg_salary))
  const maxJobs = Math.max(...selected.map(c => c.job_count))

  return {
    backgroundColor: 'transparent',
    legend: {
      data: selected.map(c => c.name),
      textStyle: { color: theme.value.legend.textStyle.color },
    },
    radar: {
      indicator: [
        { name: '薪资水平', max: maxSalary * 1.2 },
        { name: '职位数量', max: maxJobs * 1.2 },
        { name: '公司规模', max: 5 },
        { name: '发展阶段', max: 5 },
      ],
      axisName: { color: theme.value.legend.textStyle.color },
    },
    series: [{
      type: 'radar',
      data: selected.map((company, idx) => ({
        name: company.name,
        value: [
          company.avg_salary,
          company.job_count * 1000,
          company.size === '2000人以上' ? 5 : company.size === '500-2000人' ? 4 : 3,
          3,
        ],
        itemStyle: { color: theme.value.color[idx % 7] },
        areaStyle: { color: theme.value.color[idx % 7], opacity: 0.3 },
      })),
    }],
  }
})

// 加载城市数据
async function loadCityData() {
  cityLoading.value = true
  try {
    const res = await getCityAnalytics({ limit: 20 })
    if (res.success) cityData.value = res.data
  } finally {
    cityLoading.value = false
  }
}

// 加载技术数据
async function loadTechData() {
  techLoading.value = true
  try {
    const [trendsRes, combosRes] = await Promise.all([
      getTechTrends(20),
      getSkillCombinations(10),
    ])
    techTrends.value = trendsRes.data.keywords
    skillCombinations.value = combosRes.combinations
  } finally {
    techLoading.value = false
  }
}

// 加载公司数据
async function loadCompanyData() {
  companyLoading.value = true
  try {
    companies.value = await getCompanies({ limit: 20 })
  } finally {
    companyLoading.value = false
  }
}

// 切换标签页
function onTabChange(tab: string) {
  activeTab.value = tab
  if (tab === 'city' && !cityData.value) loadCityData()
  if (tab === 'tech' && techTrends.value.length === 0) loadTechData()
  if (tab === 'company' && companies.value.length === 0) loadCompanyData()
}

// 可选城市列表
const availableCities = computed(() => {
  return cityData.value?.cities.map(c => c.city) || []
})

// 可选技术列表
const availableTechs = computed(() => {
  return techTrends.value.map(t => t.keyword)
})
</script>

<template>
  <div class="space-y-5">

    <GlassCard class="p-4">
      <TabBar :tabs="tabs" :active="activeTab" @update:active="onTabChange" />

      <div class="mt-5">
        <!-- 城市对比 -->
        <div v-if="activeTab === 'city'" class="space-y-4">
          <div v-if="cityLoading" class="flex items-center justify-center py-20 text-secondary-text">
            加载中...
          </div>
          <template v-else-if="cityData">
            <!-- KPI -->
            <div class="grid grid-cols-3 gap-4">
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">对比城市数</div>
                <div class="text-2xl font-bold text-theme-primary">{{ selectedCities.length }}</div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">平均薪资差距</div>
                <div class="text-2xl font-bold text-theme-primary">
                  ¥{{ Math.round((cityData.cities.find(c => c.city === selectedCities[0])?.avg_salary || 0) / 1000) - Math.round((cityData.cities.find(c => c.city === selectedCities[selectedCities.length - 1])?.avg_salary || 0) / 1000) }}k
                </div>
              </GlassCard>
              <GlassCard class="p-4" variant="kpi">
                <div class="text-xs text-secondary-text">最高薪资城市</div>
                <div class="text-2xl font-bold text-theme-primary">
                  {{ [...cityData.cities].sort((a, b) => b.avg_salary - a.avg_salary)[0]?.city || '-' }}
                </div>
              </GlassCard>
            </div>

            <!-- 城市选择 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">选择对比城市</div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="city in availableCities"
                  :key="city"
                  class="px-3 py-1.5 rounded-lg text-sm transition-colors"
                  :class="selectedCities.includes(city)
                    ? 'bg-theme-light text-theme-primary font-medium'
                    : 'bg-white/50 text-secondary-text hover:bg-white/80'"
                  @click="
                    selectedCities.includes(city)
                      ? selectedCities = selectedCities.filter(c => c !== city)
                      : selectedCities = [...selectedCities, city].slice(0, 6)
                  "
                >
                  {{ city }}
                </button>
              </div>
            </GlassCard>

            <!-- 对比图表 -->
            <ChartCard title="城市薪资对比" :icon="MapPin">
              <VChart :option="cityCompareOption" style="height: 350px;" autoresize />
            </ChartCard>

            <!-- 详细数据 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">详细数据</div>
              <div class="overflow-x-auto">
                <table class="w-full text-sm">
                  <thead>
                    <tr class="border-b border-theme-muted">
                      <th class="text-left py-2 px-3 text-secondary-text font-medium">城市</th>
                      <th class="text-right py-2 px-3 text-secondary-text font-medium">平均薪资</th>
                      <th class="text-right py-2 px-3 text-secondary-text font-medium">最低薪资</th>
                      <th class="text-right py-2 px-3 text-secondary-text font-medium">最高薪资</th>
                      <th class="text-right py-2 px-3 text-secondary-text font-medium">职位数</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr
                      v-for="city in cityData.cities.filter(c => selectedCities.includes(c.city))"
                      :key="city.city"
                      class="border-b border-theme-muted/50 hover:bg-white/30"
                    >
                      <td class="py-2 px-3 font-medium text-theme-dark">{{ city.city }}</td>
                      <td class="text-right py-2 px-3 text-theme-primary">¥{{ (city.avg_salary/1000).toFixed(1) }}k</td>
                      <td class="text-right py-2 px-3 text-secondary-text">¥{{ (city.min_salary/1000).toFixed(1) }}k</td>
                      <td class="text-right py-2 px-3 text-secondary-text">¥{{ (city.max_salary/1000).toFixed(1) }}k</td>
                      <td class="text-right py-2 px-3 text-secondary-text">{{ city.job_count }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </GlassCard>
          </template>
        </div>

        <!-- 技术对比 -->
        <div v-else-if="activeTab === 'tech'" class="space-y-4">
          <div v-if="techLoading" class="flex items-center justify-center py-20 text-secondary-text">
            加载中...
          </div>
          <template v-else-if="techTrends.length">
            <!-- 技术选择 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">选择对比技术</div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="tech in availableTechs"
                  :key="tech"
                  class="px-3 py-1.5 rounded-lg text-sm transition-colors"
                  :class="selectedTechs.includes(tech)
                    ? 'bg-theme-light text-theme-primary font-medium'
                    : 'bg-white/50 text-secondary-text hover:bg-white/80'"
                  @click="
                    selectedTechs.includes(tech)
                      ? selectedTechs = selectedTechs.filter(t => t !== tech)
                      : selectedTechs = [...selectedTechs, tech].slice(0, 6)
                  "
                >
                  {{ tech }}
                </button>
              </div>
            </GlassCard>

            <!-- 对比图表 -->
            <ChartCard title="技术薪资与职位数对比" :icon="Code2">
              <VChart :option="techCompareOption" style="height: 350px;" autoresize />
            </ChartCard>

            <!-- 技术组合 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">热门技术组合</div>
              <div class="grid grid-cols-2 gap-3">
                <div
                  v-for="combo in skillCombinations.slice(0, 8)"
                  :key="combo.skills.join('+')"
                  class="p-3 rounded-xl bg-white/50 border border-theme-muted"
                >
                  <div class="flex flex-wrap gap-1">
                    <span
                      v-for="(skill, idx) in combo.skills"
                      :key="skill"
                      class="px-2 py-0.5 text-xs rounded-full"
                      :class="idx === 0 ? 'bg-theme-light text-theme-primary' : 'bg-gray-100 text-secondary-text'"
                    >
                      {{ skill }}
                    </span>
                  </div>
                  <div class="flex justify-between mt-2 text-xs">
                    <span class="text-secondary-text">{{ combo.count }} 个职位</span>
                    <span v-if="combo.avg_salary" class="text-theme-primary font-medium">
                      ¥{{ (combo.avg_salary/1000).toFixed(1) }}k
                    </span>
                  </div>
                </div>
              </div>
            </GlassCard>
          </template>
        </div>

        <!-- 公司对比 -->
        <div v-else-if="activeTab === 'company'" class="space-y-4">
          <div v-if="companyLoading" class="flex items-center justify-center py-20 text-secondary-text">
            加载中...
          </div>
          <template v-else-if="companies.length">
            <!-- 公司选择 -->
            <GlassCard class="p-4">
              <div class="text-sm font-semibold text-theme-dark mb-3">选择对比公司 (最多4家)</div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="company in companies.slice(0, 15)"
                  :key="company.id"
                  class="px-3 py-1.5 rounded-lg text-sm transition-colors truncate max-w-[150px]"
                  :class="selectedCompanies.includes(company.name)
                    ? 'bg-theme-light text-theme-primary font-medium'
                    : 'bg-white/50 text-secondary-text hover:bg-white/80'"
                  @click="
                    selectedCompanies.includes(company.name)
                      ? selectedCompanies = selectedCompanies.filter(n => n !== company.name)
                      : selectedCompanies = [...selectedCompanies, company.name].slice(0, 4)
                  "
                >
                  {{ company.name }}
                </button>
              </div>
            </GlassCard>

            <div v-if="selectedCompanies.length > 0" class="space-y-4">
              <!-- 雷达图 -->
              <ChartCard title="公司综合对比" :icon="Building2">
                <VChart :option="companyRadarOption" style="height: 350px;" autoresize />
              </ChartCard>

              <!-- 对比详情 -->
              <div class="grid grid-cols-2 gap-4">
                <GlassCard class="p-4">
                  <div class="text-sm font-semibold text-theme-dark mb-3">薪资对比</div>
                  <div class="space-y-2">
                    <div
                      v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                      :key="company.id"
                      class="flex items-center justify-between p-2 rounded-lg bg-white/50"
                    >
                      <span class="text-sm text-theme-dark truncate max-w-[120px]">{{ company.name }}</span>
                      <span class="font-semibold text-theme-primary">
                        ¥{{ (company.avg_salary/1000).toFixed(1) }}k
                      </span>
                    </div>
                  </div>
                </GlassCard>
                <GlassCard class="p-4">
                  <div class="text-sm font-semibold text-theme-dark mb-3">职位数对比</div>
                  <div class="space-y-2">
                    <div
                      v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                      :key="company.id"
                      class="flex items-center justify-between p-2 rounded-lg bg-white/50"
                    >
                      <span class="text-sm text-theme-dark truncate max-w-[120px]">{{ company.name }}</span>
                      <span class="font-semibold text-theme-primary">{{ company.job_count }}</span>
                    </div>
                  </div>
                </GlassCard>
              </div>

              <!-- 公司列表 -->
              <GlassCard class="p-4">
                <div class="text-sm font-semibold text-theme-dark mb-3">公司详情</div>
                <div class="space-y-3">
                  <div
                    v-for="company in companies.filter(c => selectedCompanies.includes(c.name))"
                    :key="company.id"
                    class="p-3 rounded-xl bg-white/50 border border-theme-muted"
                  >
                    <div class="flex items-start justify-between">
                      <div>
                        <div class="font-semibold text-theme-dark">{{ company.name }}</div>
                        <div class="text-xs text-secondary-text mt-1">
                          {{ company.size }} · {{ company.industry }}
                        </div>
                      </div>
                      <div class="text-right">
                        <div class="font-semibold text-theme-primary">{{ company.job_count }} 个职位</div>
                        <div class="text-xs text-secondary-text">
                          ¥{{ (company.avg_salary/1000).toFixed(1) }}k 均薪
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </GlassCard>
            </div>
            <div v-else class="text-center py-10 text-secondary-text text-sm">
              请选择要对比的公司
            </div>
          </template>
        </div>
      </div>
    </GlassCard>
  </div>
</template>
