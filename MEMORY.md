# UFC statistics platform — project memory
Updated: 2026-12-19. Source: current project planning conversation.

## Goal and decisions
Build an independent Cricinfo-like UFC website for fighter profiles, career records, streaks, fight histories, upcoming cards, results, rankings and live updates. User explicitly chose Nuxt over Next.js and requested a three-month beginner-friendly daily learning/build roadmap including advanced features. Proposed stack: Nuxt/Vue Composition API, Tailwind, Pinia, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Redis, WebSockets, charts, Docker and GitHub Actions. Working directory name is ufc-platform.

## Roadmap (84 core days + 6 proposed buffer days)
Each day pairs learning with implementation. Suggested six-hour schedule: 1.5h learning, 4h coding/testing, 0.5h notes.

| Days | Daily learning and deliverables, in order |
|---|---|
| 1–7 | Vue setup; directives/fighter card; reactivity/stats; props/emits/stat table; lifecycle/watchers; composables; homepage |
| 8–14 | Nuxt routing; dynamic fighter routes; SSR/SEO; useFetch/mock data; Tailwind responsiveness; layouts/event page; frontend integration |
| 15–21 | Pinia/rankings; search; debounce; charts; skeletons; error states; polished fighter page |
| 22–28 | FastAPI setup; list endpoint; detail endpoint; Pydantic; CRUD; service structure; API integration/tests |
| 29–35 | Normalization/schema; PostgreSQL setup; SQL CRUD; relationships; joins/history; indexes; database connection |
| 36–42 | SQLAlchemy; Alembic; fight service; repository layer; pagination; filters; integrated backend |
| 43–49 | Provider evaluation; async fetching; ETL/import; scheduling; caching; Redis; sync tests |
| 50–56 | Auth design and secure password hashing; tokens/sessions; favorites; authorization/admin; registration; session persistence; auth tests |
| 57–63 | WebSockets; pub/sub; commentary feed; state synchronization; reconnect/scaling; event broadcaster; live event page |
| 64–70 | Strike analytics; radar charts; derived metrics; aggregation; dashboard; query optimization; analytics tests |
| 71–77 | ML dataset; pre-fight features; classifier; chronological evaluation/calibration; prediction API; prediction UI; model integration |
| 78–84 | Docker; Compose; CI/CD; logging/monitoring; Lighthouse; deployment; release testing |
| 85–90 (proposed) | Fighter comparison; notifications; grounded AI summaries; semantic search; recommendations; final QA and mobile feasibility review |

## Data and scope
Core entities: fighters, events, fights, fight participants/results, round statistics, weight classes, ranking snapshots, users, favorites. Derive streaks from chronological results; distinguish UFC-only and career records, draws and no contests. Evaluate licensed MMA data providers before promising live stats. Use labeled fixtures/replays until permitted data is available. No provider, rights, pricing or live feed verified. AI predictions are experimental; avoid future-data leakage. Mobile app and full production-scale reliability may require work beyond 90 days.

## Current state
2026-12-19 · Day 1 complete. Initialized local Git on main. Built Nuxt 4 with JavaScript and a fictional professional record in frontend/app/app.vue and fighter.js. Node 24.24.0, npm 11.21.3. npm test passed (1), npm run build passed, local production HTTP response verified Mock data, Ari Vale, 12 wins, 2 losses, 1 draw and 0 no contests. Public release authorized for 23f2004548/UFC on main. GitHub visibility and write access verified.
Next Day 2: learn v-for and v-if by rendering a list of mock fighter cards with optional nicknames.
