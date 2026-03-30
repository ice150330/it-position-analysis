// 浅色系主题配置
export const lightTheme = {
  token: {
    colorPrimary: '#2563eb',
    colorInfo: '#2563eb',
    colorSuccess: '#10b981',
    colorWarning: '#f97316',
    colorError: '#ef4444',
    colorBgBase: '#f8fafc',
    colorBgContainer: '#ffffff',
    colorBgElevated: '#ffffff',
    colorBorder: '#e2e8f0',
    colorText: '#1e293b',
    colorTextSecondary: '#64748b',
    borderRadius: 8,
    wireframe: false,
  },
};

// 图表主题
export const chartTheme = {
  color: ['#2563eb', '#7c3aed', '#f97316', '#10b981', '#06b6d4', '#ec4899', '#f59e0b'],
  backgroundColor: 'transparent',
  textStyle: { color: '#64748b' },
  title: { textStyle: { color: '#1e293b' } },
  legend: { textStyle: { color: '#64748b' } },
  tooltip: {
    backgroundColor: 'rgba(255,255,255,0.95)',
    borderColor: '#e2e8f0',
    textStyle: { color: '#1e293b' },
    boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)',
  },
  grid: { borderColor: '#e2e8f0' },
  xAxis: {
    axisLine: { lineStyle: { color: '#e2e8f0' } },
    axisLabel: { color: '#64748b' },
    splitLine: { lineStyle: { color: '#f1f5f9' } },
  },
  yAxis: {
    axisLine: { lineStyle: { color: '#e2e8f0' } },
    axisLabel: { color: '#64748b' },
    splitLine: { lineStyle: { color: '#f1f5f9' } },
  },
};
