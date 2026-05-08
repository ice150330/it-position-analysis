# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

IT岗位招聘数据分析平台 — a full-stack data visualization platform for analyzing IT job market data from Lagou (25,591 records). The backend is Python/FastAPI with SQLite; the frontend is Vue 3.4 + Tailwind CSS + ECharts.

**Note:** The README.md is outdated — it references React, Ant Design, and old file names. The frontend is Vue 3.4 + Tailwind CSS. Trust the actual code in `frontend/src/`.

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.12, FastAPI 0.109, SQLite, Pandas, Pydantic v2 |
| Data Mining | scikit-learn, XGBoost, NetworkX |
| Optional AI | sentence-transformers (BERT), Prophet — code auto-degrades if missing |
| Frontend | Vue 3.4, TypeScript 5.9 (strict), Vite 5, Tailwind CSS 3.4, Pinia, Vue Router, vue-echarts, lucide-vue-next |

**Frontend constraint:** `tsconfig.app.json` has `noUnusedLocals: true` and `noUnusedParameters: true`. Unused variables/imports will fail the production build (`npm run build` runs `vue-tsc --noEmit` first). There is currently no test framework, ESLint, or Prettier configured.

## Common Commands

### Backend

```bash
# Install deps
cd backend && pip install -r requirements.txt

# Start dev server (hot reload on)
python scripts/run.py --reload
# or direct uvicorn
cd backend && python -m uvicorn app.main:app --reload --port 8000

# Start production (no reload, serves frontend/dist/)
python scripts/run.py --no-reload
```

### Frontend

```bash
cd frontend && npm install

# Dev server (port 5173, proxies /api to localhost:8000)
npm run dev

# Production build (vue-tsc --noEmit && vite build → outputs to frontend/dist/)
npm run build
```

### Database & Models

```bash
# Initialize DB + import CSV (first run only)
python scripts/init_db.py
# Requires data/招聘信息1.csv to exist

# Train ML models (XGBoost + Prophet)
python scripts/train_models.py
# Models saved to backend/models/
```

### Both Together

```bash
# Starts backend (no-reload) + frontend dev server in parallel
python scripts/start_all.py
```

## High-Level Architecture

### Backend (`backend/app/`)

**Entry point:** `main.py` mounts 7 router modules under versioned `/api/v{1,2,3}` prefixes. It also serves `frontend/dist/` as static files in production. v1 is the original split (analysis/data/mining); v2/v3 add extended endpoints.

**Router modules** (each is a FastAPI `APIRouter`):

| Router | Prefix | Prefix Defined In | Purpose |
|--------|--------|-------------------|---------|
| `v1_analysis` | `/api/v1/analysis` | `main.py` (`include_router`) | Overview stats, city/exp/tech salary rankings, salary distribution |
| `v1_data` | `/api/v1/data` | `main.py` (`include_router`) | Filter options, paginated job listings |
| `v1_mining` | `/api/v1/mining` | Router file itself | K-Means clustering, salary prediction, job recommendation, anomaly detection |
| `v2_core` | `/api/v2` | Router file itself | Extended overview, companies, skills, job filtering |
| `v2_advanced` | `/api/v2-adv` | Router file itself | Map heatmap, XGBoost salary predictor v2, skill network |
| `v3_advanced` | `/api/v3` | Router file itself | BERT job matching, Prophet forecasting, salary negotiation tips, career path |
| `v3_analytics` | `/api/v3/analytics` | Router file itself | City analytics, trend comparison |

**Services layer** (`backend/app/services/`):

- `data_processor.py` — CSV import, data cleaning, salary parsing
- `data_mining.py` — K-Means, LinearRegression, TF-IDF + cosine similarity, anomaly detection via IQR
- `salary_predictor_v2.py` — XGBoost model wrapper (falls back to RandomForest if XGBoost missing)
- `skill_network.py` — skill co-occurrence graph (NetworkX)
- `map_data.py` — geo data for China map heatmap
- `analytics_engine.py` — advanced analytics aggregations
- `trend_forecaster.py` — Prophet time-series (falls back to linear regression)
- `bert_matcher.py` — BERT semantic job matching (falls back to TF-IDF)
- `feature_encoder.py` — **single source of truth** for feature encoding: `EXP_MAP`, `EDU_MAP`, `CITY_TIER`, `TECH_KEYWORDS`

**Database** (`backend/app/database.py`):

- SQLite at `backend/database/jobs.db`
- Thread-local connection cache for performance (`_connection_cache`)
- `init_database()` creates tables: `jobs`, `tech_keywords`, `skills`, `companies`, `tech_trends`, `skill_relations`

**Model training** (`backend/app/training/`):

- `train_xgboost.py` — trains on DB data, saves to `backend/models/salary_predictor_v2.pkl`
- `train_prophet.py` — trains per-skill time-series, saves to `backend/models/prophet_*.pkl`

### Frontend (`frontend/src/`)

**Entry:** `main.ts` → `App.vue`

**Layout:**
- `layouts/Header.vue` — **floating capsule** fixed at `top-5`, `max-w-[1200px]` with inline `width: calc(100% - 80px)` (do NOT use `w-full` — it would defeat the floating capsule design). Inner div uses `.header-glass` (72px tall, `px-6`). Shows page title + subtitle via `inject('headerInfo')`. Includes dark/light mode toggle button (Sun/Moon icons from lucide).
- `App.vue` — applies `.canvas pt-[100px]` so content scrolls under the floating header. Contains a fixed decorative blur orb (`top: -80px`) that gives the header's `backdrop-filter` something colored to blur.
- `components/DockNav.vue` — bottom dock with 6 page links, each tab has independent `--dock-color`/`--dock-color-hover` via inline style bindings (not shared `--t-primary`)
- `components/TabBar.vue` — glass-morphism tab switcher used within views. Uses outer `flex justify-center` + inner `inline-flex` so it sizes to content and centers in the parent.
- App uses `data-theme` for color theme (8 themes: indigo, teal, amber, violet, rose, cyan, copper, sage) and `data-color-mode` for dark/light mode

**State:**
- `stores/app.ts` — Pinia store for theme, dark/light colorMode (with localStorage persistence + system preference detection), loading, KPI data
- `stores/filters.ts` — Pinia store for job filter state

**Routing:** `router/index.ts` uses hash history (`createWebHashHistory`). All 6 routes are lazy-loaded. `router.beforeEach` sets the theme in the Pinia store from route `meta.theme`.

**Pages** (6 views in `frontend/src/views/`, each bound to a theme color):

| Route | View | Theme |
|-------|------|-------|
| `/` | `OverviewView.vue` | indigo |
| `/analytics` | `AnalyticsView.vue` | teal |
| `/mining` | `MiningView.vue` | amber |
| `/explore` | `ExploreView.vue` | violet |
| `/insights` | `InsightsView.vue` | rose |
| `/compare` | `CompareView.vue` | cyan |

Each view uses `provide('headerInfo', { title, subtitle })` (both `ComputedRef<string>`) to feed `Header.vue`. Subtitles should describe the actual page content, not be generic.

**Composables:**
- `useAutoScale.ts` — window resize handler (currently natural flow, not fixed canvas)
- `useEchartsTheme.ts` — reads CSS variables via `getComputedStyle`, generates an ECharts theme object dynamically; watches both route changes and `colorMode` to rebuild on dark/light switch. Returns `{ theme }` (a `Ref<EChartsTheme>`). The `theme.value.color` palette has **7 stops** indexed 0–6: indices 0–5 are the primary color at decreasing opacity (1.0, 0.8, 0.6, 0.4, 0.3, 0.2), and **index 6 is fully transparent (`rgba(...,0)`)** — use it for the bottom of area-chart gradients. All ECharts instances should use this composable rather than hardcoded colors.

**API layer:** `services/api.ts` — pure axios, framework-agnostic. Uses base URLs for v1/v2/v2-adv/v3 endpoints.

**Components:**
- `GlassCard.vue` — props `strong?`, `hoverEffect?`, `kpi?`. The `kpi` prop applies `.kpi-card` (left accent bar + subtle top tint) for KPI cells.
- `ChartCard.vue` — wraps GlassCard with an icon + title row above the slot. Props: `title: string`, `icon: Component`. Use this instead of inlining the icon/title block.
- `GlassButton.vue` — buttons with primary/secondary variants and size options.

**Styling rules enforced in code:**
- Colors only via CSS variables / Tailwind `theme-*` classes
- No hardcoded hex values in components — use `theme.value.color[i]` from `useEchartsTheme` for chart colors
- Glass effects via `.glass`, `.glass-strong`, `.glass-thick`, `.glass-float`, `.glass-gaussian`, `.header-glass` (defined in `global.scss`)
- `.glass-strong` is an additive modifier: only overrides `background` and `box-shadow` so it composes with `.glass-thick` without conflict
- `.kpi-card` adds left gradient bar + top tint overlay; combine with `.glass-thick` (via `<GlassCard kpi>`)
- Card icon gradient: `.card-icon-gradient` — uses `var(--card-icon-bg-start/end)` from `card-theme.css`
- Card icon glow: `.card-icon-glow` — theme-colored drop-shadow for chart title icons
- Starfield uses dedicated CSS vars `--starfield-dot/-bright/-dim` (defined per-theme in `theme.css`); in dark mode they fall back to `--t-primary/medium/muted` since the theme tints are bright enough on dark backgrounds
- No `ant-design-vue` (pure Tailwind + native HTML)
- Icons only from `lucide-vue-next`, stroke-width 2 by default (DockNav inactive icons use 1.5 for subtlety)
- Single `.vue` file should stay under 300 lines

## Key Files & Relationships

```
backend/app/main.py
  → mounts 7 routers
  → serves frontend/dist/ in production (catch_all returns index.html for non-API paths)

backend/app/database.py
  → SQLite connection cache
  → init_database() called by scripts/init_db.py

backend/app/services/feature_encoder.py
  → single source of truth for EXP_MAP, EDU_MAP, CITY_TIER, TECH_KEYWORDS
  → used by data_mining.py, salary_predictor_v2.py, training scripts

scripts/init_db.py
  → calls init_database() + data_processor.import_data()

scripts/train_models.py
  → calls train_xgboost.main() + train_prophet.main()

frontend/src/App.vue
  → mounts decorative blur orb, Header, DockNav, RouterView
  → applies data-theme and data-color-mode to root
  → .canvas has pt-[100px] to clear the floating header capsule

frontend/src/services/api.ts
  → pure axios, imported by all views
  → types at frontend/src/types/index.ts

frontend/src/styles/theme.css
  → CSS variables for colors, glass backgrounds, accent colors, chart theming
  → starfield vars per theme: --starfield-dot / -bright / -dim
  → --glass-header-bg: 0.72 (light) / dark variant under [data-color-mode="dark"]
  → [data-color-mode="dark"] block overrides variables for dark mode

frontend/src/styles/global.scss
  → glass morphism classes (.glass, .glass-gaussian, .glass-thick, .glass-float, .header-glass)
  → .header-glass = floating capsule: blur(20px) saturate(1.6), border 1px white/0.85, radius 20px,
    dual-layer shadow (0 8px 32px rgba(30,41,59,0.08), 0 1px 3px rgba(30,41,59,0.04))
  → .kpi-card = left accent bar + subtle top tint (combine with .glass-thick)
  → starfield background animation (twinkling dots, density 600x340)

frontend/src/styles/card-theme.css
  → defines --card-icon-bg-start/end per theme (used by .card-icon-gradient)
  → each theme has a unique 2-stop gradient for chart title icons

frontend/src/composables/useEchartsTheme.ts
  → dynamically builds ECharts theme from CSS custom properties
  → palette has 7 entries; color[6] is transparent for area-chart bottoms
  → must be called in any view/component that renders charts
```

## Critical Pitfalls

- **ComputedRef + ECharts crash:** When you put `computed` chart options into a plain JS object/Map (e.g., `chartMap[key] = { option: cityOption }`), the stored value is a `ComputedRef`, not the unwrapped object. Passing it directly to `<VChart :option="...">` causes ECharts' deep clone to recurse into Vue's reactive internals → `Maximum call stack size exceeded`. Fix: access `.value` explicitly in the template (`:option="chartMap[key].option.value"`). This bit `AnalyticsView.vue`. Auto-unwrap only happens for refs that are *direct* properties of the setup-script scope, not refs nested inside plain objects.

- **Header width:** Do not use `w-full` or `100vw` for `<header>` — it must be a centered floating capsule (`max-w-[1200px]` + inline `width: calc(100% - 80px)`). The inline style is required because Tailwind's arbitrary `w-[calc(...)]` values don't always parse cleanly.

- **Canvas top padding:** `App.vue`'s `.canvas` uses `pt-[100px]` (top-5 + 72px height + 8px gap). Changing the header height/top requires updating this padding.

- **CORS:** `allow_origins=["*"]` with `allow_credentials=False`. Do not change both to True simultaneously or browsers reject requests.

- **Stale comment in main.py:** Line ~60 says "让React Router处理" — the frontend is Vue Router, not React. Fix the comment if editing that file.

## Development Notes

- **Optional deps:** `sentence-transformers` and `prophet` are commented out in `requirements.txt`. If you install them, BERT matching and Prophet forecasting activate automatically; otherwise TF-IDF and linear regression are used as fallbacks.
- **Frontend dev proxy:** `vite.config.ts` proxies `/api` to `localhost:8000` with 60s timeout. The frontend dev server runs on `5173`, backend on `8000`.
- **Production:** Build frontend (`npm run build`), then run backend (`python scripts/run.py --no-reload`). Backend serves `frontend/dist/index.html` for all non-API routes (via `catch_all` in `main.py`).
- **Database:** `backend/database/jobs.db` is a SQLite file. Do not commit it. It is gitignored.
- **Dark mode:** Toggled via Header button, persisted in localStorage (`app-color-mode` key). Falls back to `prefers-color-scheme: dark` media query. Dark mode variables are in `theme.css` under `[data-color-mode="dark"]`.
- **Build config:** `vite.config.ts` splits ECharts into a separate chunk (`manualChunks: { echarts: ['echarts'] }`). SCSS uses the modern compiler API (`api: 'modern-compiler'`).
- **Memory files:** `.claude/projects/*/memory/` persists across conversations. Use it for cross-session context.
- **Data file:** `scripts/init_db.py` expects `data/招聘信息1.csv`. If missing, initialization prints a warning and creates empty tables.
- **Start all caveat:** `scripts/start_all.py` starts the backend with `--no-reload` (production mode) and the frontend with `npx vite` (dev mode). For active backend development, run `python scripts/run.py --reload` separately instead.
