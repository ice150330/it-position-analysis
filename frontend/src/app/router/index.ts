import { createRouter, createWebHashHistory } from 'vue-router'
import { useThemeStore } from '@/stores/theme'

const routes = [
  {
    path: '/',
    name: 'overview',
    component: () => import('@/features/overview/pages/OverviewPage.vue'),
    meta: { theme: 'indigo', label: '概览', icon: 'LayoutDashboard' },
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: () => import('@/features/analytics/pages/AnalyticsPage.vue'),
    meta: { theme: 'teal', label: '分析', icon: 'BarChart3' },
  },
  {
    path: '/mining',
    name: 'mining',
    component: () => import('@/features/mining/pages/MiningPage.vue'),
    meta: { theme: 'amber', label: '挖掘', icon: 'Cpu' },
  },
  {
    path: '/explore',
    name: 'explore',
    component: () => import('@/features/explore/pages/ExplorePage.vue'),
    meta: { theme: 'violet', label: '探索', icon: 'Compass' },
  },
  {
    path: '/insights',
    name: 'insights',
    component: () => import('@/features/insights/pages/InsightsPage.vue'),
    meta: { theme: 'rose', label: '洞察', icon: 'Brain' },
  },
  {
    path: '/compare',
    name: 'compare',
    component: () => import('@/features/compare/pages/ComparePage.vue'),
    meta: { theme: 'cyan', label: '对比', icon: 'GitCompare' },
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

router.beforeEach((to) => {
  const theme = to.meta.theme as string | undefined
  if (theme) {
    const themeStore = useThemeStore()
    themeStore.setTheme(theme)
  }
})

export default router
