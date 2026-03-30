// 项目2.0 深色科技主题配置
// 灵感来源: DataV + 阿里云DataWorks + 赛博朋克风格

export const darkTheme = {
  // 核心颜色系统
  token: {
    // 基础色彩
    colorPrimary: '#00d4ff',           // 科技青 - 主色调
    colorPrimaryHover: '#33ddff',
    colorPrimaryActive: '#00a8cc',
    
    // 背景系统 - 深色层次
    colorBgBase: '#0a0a0a',            // 最深背景
    colorBgContainer: '#0f172a',       // 容器背景
    colorBgElevated: '#1e293b',        // 浮层背景
    colorBgLayout: '#0a0a0f',          // 布局背景
    
    // 文字颜色
    colorText: '#f1f5f9',              // 主文字
    colorTextSecondary: '#94a3b8',     // 次要文字
    colorTextTertiary: '#64748b',      // 辅助文字
    
    // 边框颜色
    colorBorder: '#1e293b',
    colorBorderSecondary: '#334155',
    
    // 功能色
    colorSuccess: '#22c55e',           // 成功绿
    colorWarning: '#f59e0b',           // 警告橙
    colorError: '#ef4444',             // 错误红
    colorInfo: '#3b82f6',              // 信息蓝
    
    // 圆角
    borderRadius: 8,
    borderRadiusLG: 12,
    borderRadiusSM: 4,
    
    // 字体
    fontFamily: '"Inter", "PingFang SC", "Microsoft YaHei", sans-serif',
  },
  
  // 组件级覆盖
  components: {
    Card: {
      colorBgContainer: 'rgba(30, 41, 59, 0.6)',
      colorBorder: 'rgba(0, 212, 255, 0.2)',
      borderRadius: 12,
      boxShadow: '0 0 20px rgba(0, 212, 255, 0.1)',
    },
    Button: {
      colorPrimary: '#00d4ff',
      colorPrimaryHover: '#33ddff',
      colorPrimaryActive: '#00a8cc',
      borderRadius: 8,
    },
    Table: {
      colorBgContainer: 'rgba(15, 23, 42, 0.8)',
      colorText: '#f1f5f9',
      borderColor: '#1e293b',
      headerBg: 'rgba(30, 41, 59, 0.8)',
    },
    Select: {
      colorBgContainer: 'rgba(30, 41, 59, 0.8)',
      colorBorder: '#334155',
    },
    Input: {
      colorBgContainer: 'rgba(30, 41, 59, 0.8)',
      colorBorder: '#334155',
      colorText: '#f1f5f9',
    },
    Modal: {
      colorBgElevated: '#1e293b',
      colorText: '#f1f5f9',
    },
    Menu: {
      colorBgContainer: '#0f172a',
      colorItemBgSelected: 'rgba(0, 212, 255, 0.15)',
      colorItemTextSelected: '#00d4ff',
    },
  },
};

// CSS变量 - 全局可用
export const darkCSSVariables = `
  :root {
    /* 核心色彩 */
    --color-primary: #00d4ff;
    --color-primary-light: #33ddff;
    --color-primary-dark: #00a8cc;
    
    --color-purple: #7c3aed;
    --color-orange: #f59e0b;
    --color-green: #22c55e;
    --color-red: #ef4444;
    
    /* 背景层次 */
    --bg-base: #0a0a0a;
    --bg-container: #0f172a;
    --bg-elevated: #1e293b;
    --bg-layout: #0a0a0f;
    
    /* 文字颜色 */
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --text-tertiary: #64748b;
    
    /* 边框 */
    --border-primary: #1e293b;
    --border-secondary: #334155;
    
    /* 特效 */
    --glow-primary: 0 0 20px rgba(0, 212, 255, 0.3);
    --glow-purple: 0 0 20px rgba(124, 58, 237, 0.3);
    --glow-orange: 0 0 20px rgba(245, 158, 11, 0.3);
    
    /* 玻璃拟态 */
    --glass-bg: rgba(30, 41, 59, 0.6);
    --glass-border: rgba(255, 255, 255, 0.1);
    --glass-blur: blur(20px);
  }
`;

// 霓虹发光效果CSS类
export const neonEffects = {
  primary: {
    boxShadow: '0 0 10px rgba(0, 212, 255, 0.3), 0 0 20px rgba(0, 212, 255, 0.2), 0 0 30px rgba(0, 212, 255, 0.1)',
    borderColor: 'rgba(0, 212, 255, 0.5)',
  },
  purple: {
    boxShadow: '0 0 10px rgba(124, 58, 237, 0.3), 0 0 20px rgba(124, 58, 237, 0.2)',
    borderColor: 'rgba(124, 58, 237, 0.5)',
  },
  orange: {
    boxShadow: '0 0 10px rgba(245, 158, 11, 0.3), 0 0 20px rgba(245, 158, 11, 0.2)',
    borderColor: 'rgba(245, 158, 11, 0.5)',
  },
};

// 渐变背景
export const gradients = {
  primary: 'linear-gradient(135deg, #00d4ff 0%, #7c3aed 100%)',
  dark: 'linear-gradient(180deg, #0a0a0a 0%, #0f172a 100%)',
  card: 'linear-gradient(145deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.6) 100%)',
  glow: 'radial-gradient(circle at 50% 50%, rgba(0, 212, 255, 0.1) 0%, transparent 70%)',
};
