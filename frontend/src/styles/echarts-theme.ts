/* ============================================
   ECharts Theme - IT Analytics Platform
   Minimal Glass Design System
   ============================================ */

// Shared color palette - low saturation
export const chartColors = [
  '#4F46E5', // Indigo
  '#0D9488', // Teal
  '#D97706', // Amber
  '#7C3AED', // Violet
  '#BE185D', // Pink
  '#0891B2', // Cyan
  '#65A30D', // Lime
];

// Light theme configuration
export const lightTheme = {
  color: chartColors,
  backgroundColor: 'transparent',
  textStyle: {
    color: '#475569',
    fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, sans-serif',
  },
  title: {
    textStyle: {
      color: '#1E293B',
      fontWeight: 600,
    },
    subtextStyle: {
      color: '#64748B',
    },
  },
  legend: {
    textStyle: {
      color: '#475569',
    },
  },
  tooltip: {
    backgroundColor: 'rgba(255, 255, 255, 0.95)',
    borderColor: '#E2E8F0',
    borderWidth: 1,
    textStyle: {
      color: '#1E293B',
    },
    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)',
  },
  grid: {
    borderColor: 'rgba(30, 41, 59, 0.08)',
  },
  xAxis: {
    axisLine: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(30, 41, 59, 0.06)',
      },
    },
  },
  yAxis: {
    axisLine: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(30, 41, 59, 0.06)',
      },
    },
  },
  categoryAxis: {
    axisLine: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(30, 41, 59, 0.06)',
      },
    },
  },
  valueAxis: {
    axisLine: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#CBD5E1',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(30, 41, 59, 0.06)',
      },
    },
  },
};

// Dark theme configuration
export const darkTheme = {
  color: chartColors,
  backgroundColor: 'transparent',
  textStyle: {
    color: '#94A3B8',
    fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, sans-serif',
  },
  title: {
    textStyle: {
      color: '#F1F5F9',
      fontWeight: 600,
    },
    subtextStyle: {
      color: '#64748B',
    },
  },
  legend: {
    textStyle: {
      color: '#94A3B8',
    },
  },
  tooltip: {
    backgroundColor: 'rgba(30, 41, 59, 0.95)',
    borderColor: '#334155',
    borderWidth: 1,
    textStyle: {
      color: '#F1F5F9',
    },
    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.3)',
  },
  grid: {
    borderColor: 'rgba(255, 255, 255, 0.08)',
  },
  xAxis: {
    axisLine: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(255, 255, 255, 0.06)',
      },
    },
  },
  yAxis: {
    axisLine: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(255, 255, 255, 0.06)',
      },
    },
  },
  categoryAxis: {
    axisLine: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(255, 255, 255, 0.06)',
      },
    },
  },
  valueAxis: {
    axisLine: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisTick: {
      lineStyle: {
        color: '#475569',
      },
    },
    axisLabel: {
      color: '#64748B',
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(255, 255, 255, 0.06)',
      },
    },
  },
};

// Helper to register theme with ECharts
export const registerTheme = (echarts: typeof import('echarts')) => {
  echarts.registerTheme('it-analytics-light', lightTheme);
  echarts.registerTheme('it-analytics-dark', darkTheme);
};

// Helper to get current theme config
export const getChartTheme = (isDark: boolean) => {
  return isDark ? darkTheme : lightTheme;
};

export default { lightTheme, darkTheme, chartColors };
