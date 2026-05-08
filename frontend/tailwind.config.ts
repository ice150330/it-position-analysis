import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{vue,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        theme: {
          primary: 'var(--t-primary)',
          light: 'var(--t-light)',
          muted: 'var(--t-muted)',
          medium: 'var(--t-medium)',
          dark: 'var(--t-dark)',
          soft: 'var(--t-soft)',
        },
        glass: {
          bg: 'var(--glass-bg)',
          border: 'var(--glass-border)',
          strong: 'var(--glass-strong)',
        },
      },
      fontFamily: {
        sans: ['Inter', '"PingFang SC"', '"Microsoft YaHei"', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
      backdropBlur: {
        'xs': '2px',
        '2xl': '40px',
        '3xl': '64px',
      },
      boxShadow: {
        dock: '0 12px 40px rgba(30,41,59,0.08)',
        'glass': '0 8px 32px rgba(0,0,0,0.08)',
        'glass-hover': '0 20px 60px rgba(0,0,0,0.12)',
        'glow': '0 0 20px rgba(var(--t-primary), 0.4)',
        'glow-lg': '0 0 40px rgba(var(--t-primary), 0.5)',
      },
    },
  },
  plugins: [],
} satisfies Config
