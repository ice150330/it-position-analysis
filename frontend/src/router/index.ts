import { createRouter, createWebHashHistory } from 'vue-router'
import { useAppStore } from '@/stores/app'

const routes = [
  {
    path: '/',
    name: 'overview',
    component: () => import('@/views/OverviewView.vue'),
    meta: { theme: 'indigo', label: '概览', icon: 'LayoutDashboard' },
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: () => import('@/views/AnalyticsView.vue'),
    meta: { theme: 'teal', label: '分析', icon: 'BarChart3' },
  },
  {
    path: '/mining',
    name: 'mining',
    component: () => import('@/views/MiningView.vue'),
    meta: { theme: 'amber', label: '挖掘', icon: 'Cpu' },
  },
  {
    path: '/explore',
    name: 'explore',
    component: () => import('@/views/ExploreView.vue'),
    meta: { theme: 'violet', label: '探索', icon: 'Compass' },
  },
  {
    path: '/insights',
    name: 'insights',
    component: () => import('@/views/InsightsView.vue'),
    meta: { theme: 'rose', label: '洞察', icon: 'Brain' },
  },
  {
    path: '/compare',
    name: 'compare',
    component: () => import('@/views/CompareView.vue'),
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
    const appStore = useAppStore()
    appStore.setTheme(theme)
  }
})

export default router
