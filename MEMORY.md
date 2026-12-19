# UFC statistics platform — project memory
Updated: 2026-12-19. Source: current project planning conversation.

## Goal and decisions
Build an independent Cricinfo-like UFC website for fighter profiles, career records, streaks, fight histories, upcoming cards, results, rankings and live updates. User chose standalone Vue 3 with Vite and Flask and requested a three-month beginner-friendly daily learning/build roadmap including advanced features. Proposed stack: Vue Composition API, Tailwind, Pinia, Flask, PostgreSQL, SQLAlchemy, Alembic, Redis, WebSockets, charts, Docker and GitHub Actions. Working directory name is ufc-platform.

## Roadmap (84 core days + 6 proposed buffer days)
Each day pairs learning with implementation. Suggested six-hour schedule: 1.5h learning, 4h coding/testing, 0.5h notes.

| Days | Daily learning and deliverables, in order |
|---|---|
| 1–7 | Vue setup; directives/fighter card; reactivity/stats; props/emits/stat table; lifecycle/watchers; composables; homepage |
| 8–14 | Vue Router; dynamic fighter routes; page metadata and SEO; fetch/mock data; Tailwind responsiveness; layouts/event page; frontend integration |
| 15–21 | Pinia/rankings; search; debounce; charts; skeletons; error states; polished fighter page |
| 22–28 | Flask application structure; list endpoint; expand detail endpoint; request validation; CRUD; service structure; API integration/tests |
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
2026-12-19 · Day 1 revision. Replaced Nuxt with client-rendered Vue 3 and Vite. Flask serves a mock record at GET /api/fighters/ari-vale. Verified two Flask tests, two JavaScript tests, production build, proxied HTTP response and Chromium retry followed by layout checks at 360 and 1280px. No deployment. Superseded by the Day 1–70 work below.

## 2026-12-19 · Days 1–70 implementation

The user requested the full range and authorized publishing to 23f2004548/UFC main. Roundbook is the demo name. Standalone Vue 3, Vue Router, Pinia, Tailwind, Flask and SQLAlchemy replace the original Nuxt setup. See LEARN.md for individual exercises, README.md for setup and OPERATIONS.md for optional services and provider evaluation.

- Days 1–21: responsive overview, event pages, searchable division rankings, dynamic profiles, metadata, career and UFC splits, charts and loading/error states.
- Days 22–42: validated API, admin management for unlinked fighters, migration, relational data, ordered joins, indexes, pagination, filters and computed histories.
- Days 43–56: repeatable fictional season, async JSON adapter, scheduled sync, Redis cache, session accounts, CSRF, rate limits, role checks and favorites.
- Days 57–70: Socket.IO commentary, Redis broadcaster, reconnect, pause/resume, round breakdowns, derived statistics, radar and comparison bars.
- Verified nine backend tests, three JavaScript tests, npm ci and Vite build. Ran migrations, imports and Chromium checks using SQLite and PostgreSQL with Redis. Tested the full demo at 1280 and 360 pixels including reconnect and persistent favorites. Fixed an empty home leaderboard and added a division-switch regression check.
- Limits: fictional season only. HTTP adapter tested with a mock transport. No commercial feed, deployment, production load test or Docker Desktop verification. Five reads load a full demo season. Pagination happens after the snapshot. No claim of completed study time.
- Next: Day 71 dataset design is outside this delivery. Keep fictional data separate from any future licensed material.

## 2026-12-19 · Historical records update

User requested real UFC history and authorized publishing to public main. The default page now opens the independent read-only archive (backend/history.py and frontend/app/History.vue). Snapshot through 2026-12-12 includes 9,048 distinct bouts at 801 events and 2,794 name-based fighter entries. See backend/archive/README.md for attribution, source revision, excluded rows and identity caveats. Fighter records are UFC-only. The previous fictional data is confined to demo routes starting at /demo. No real rankings, live feed or real-fighter favorites added.

Verified compressed files against the upstream Git blob IDs, 13 Python tests, three JavaScript tests, Vite build and desktop/mobile Chromium flows. Next data task is to reconcile name variants against persistent fighter IDs before automating snapshot refreshes.

## 2026-12-19 · Real-data sports desk

The latest request supersedes the fictional season. The user approved public GitHub publication. Retired the generator, scheduled mock imports, replay, synthetic profiles, old write API and related UI. Retain only accounts and real archive favorites in the active database. See OPERATIONS.md for the backup-first migration.

- The front page now leads with the latest archived result, event ticker, reporting links and upcoming matchups. Added round-by-round fight centers, athlete measurements, performance rates, prior meetings, comparisons, dated men's and women's pound-for-pound lists, and a filterable record book. Frontend data sources and dates are recorded in OPERATIONS.md.
- Added source-verified UFCStats tables from the pinned revision. 9,025 bouts have complete paired stats out of 9,048 results. 2,767 athlete entries have matched measurements. Missing values remain unreported. Source naming and eligibility limitations still apply.
- Verified eight Python tests and four JavaScript tests, Vite build and Chromium desktop/mobile flows. SQLite upgrade on a copy removed the previous 102 fictional bouts and retained a test account. PostgreSQL upgraded from the previous schema and passed the migration check. Production hosting has not been tested.
- Next: licensed live data, scheduled editorial refreshes and additional identity reconciliation remain open. No live coverage, video hosting or automatic rankings refresh is enabled.

## 2026-12-19 · Portraits and event banners

User approved public publication to 23f2004548/UFC. Added circular portraits keyed by fighter ID, event pairings, a shared generated arena backdrop and searchable photo attribution. 546 of 2,794 entries have a Commons match based on MMA article and image metadata. 77 thumbnails are bundled in two WebP sheets. 469 depend on external availability. The other 2,248 show initials. Remote links were sampled, not verified individually. Bulk retrieval stopped after rate limiting. No official UFC photo package was copied.

Verified 9 Python and 4 frontend tests, production build, desktop and mobile Chromium checks including loaded local sheets, event cards, fallback behavior with Wikimedia blocked and the credits search. Next work requires additional licensed portraits and identity review. The README describes local overrides.

## 2026-12-19 — Division and P4P rankings

Checked UFC.com/rankings. Media (Dec 15) has 11 divisions plus men's and women's P4P. Meta (Dec 12) has 11 divisions. All 382 placements matched archive IDs. Home and Rankings share frontend/app/rankings.json. Run backend/refresh_rankings.py as documented in README for manual refresh. Review source changes before publishing.

Passed 9 backend tests, 4 frontend tests, production build, identical repeat import from saved HTML, Chromium checks of 24 lists, search rank preservation and mobile layout. Public push approved. Next step is to refresh and verify the snapshot after the next UFC rankings release.

## 2026-12-19 — Roadmap 1–8 and public edition

Approved public GitHub push and free publication using public data. Static Vue edition published at https://roundbook-ufc.ornatesesame512.chatgpt.site with Flask-exported public records. Railway trial expired. No paid resources created. Static favorites and notification read state use browser storage. Flask accounts remain in the full server edition. Container setup added but Docker unavailable here.

Implemented archive update validation and scheduled workflow, permitted local rankings import with history, per-bout trends, radar chart, countdowns and saved-fighter notifications. Added banner styling and the missing Saint Denis Commons reference. 547 portraits mapped, 2,247 initials. No verified public in-app live feed. Links open official coverage and recorded stats remain labeled final.

Passed 12 backend tests, 4 frontend tests, production and static builds, desktop/mobile Chromium checks and a same-snapshot staged import. Static preview showed the homepage, chart and countdowns. Next verify first upstream workflow run, republish static data after changes, review portrait identities and source licensed live stats. No rankings scraping.

## 2026-12-19 — Android and mobile integration

Built the initial test-signed Roundbook.apk from the roundbook-mobile branch. Verified APK signatures v2 and v3 and exercised offline bundled pages at phone width with Chromium. No Android hardware or emulator test. The hosted web edition deployed successfully to the existing URL using a Worker with D1. Admin privileges require explicit configuration. Full photo coverage remains unavailable.

Found newer Vercel, database and analytics changes on main. Preserved them and integrated the Android build, phone navigation and export compatibility separately. The Actions workflow publishes public statistics for the Worker without publishing user accounts. Next check the first data release and physical-device behavior. Keep production signing credentials out of the repository.

## 2026-12-19 — Phase 1 release

Published the hosted Vue archive with ChatGPT account recovery links, owner dashboard access via private hosting settings, and database-backed corrections. Owner sign-in still needs a real account check. Added standalone Flask recovery codes, mobile layout improvements and deferred loading for heavy views. Android 1.1.0 uses a separate test package with local favorites.

Added nine portrait mappings (613 total). Keep initials when unavailable. Checked 215 defense dates against the archive and added sources for 14 repeat wins. Independent verification of all title bouts and full licensed portrait coverage remain open.

Passed 16 Python, 4 frontend and 3 hosted worker tests. Replaying UFC 335 restored 9,035 to 9,048 bouts. Confirmed public data revision matches release.txt. Verify the next scheduled run after a new card. Hosted artifact validated and deployment succeeded. APK v2/v3 signatures and offline Chromium tests passed. Physical Android device testing remains open.

## 2026-12-20 — Phase 2 and 3 local build

Built Fight Lab with scored historical leaders, standardized similarity, direct comparisons, a local statistical question matcher, four fighter examples across three camps, a free community pick league and historical logistic regression. Added alert categories and a manually sourced round desk. No automatic live feed. The historical model scored 678/1122 against 685 equivalent baseline points through 2026-12-12. Keep the weaker result visible. No future picks published.

Added hosted view/error counters, privacy controls, rolling same-database snapshots, health and uptime checks, single-page sitemap and domain/verification configuration. See OPERATIONS.md. External domain, Search Console, independent backup storage and full license review remain open.

Passed 17 Python, 7 Vue utility and 7 Worker tests. Chromium passed 360px and 1280px with stubbed session and no external network. Worker assets and Vue production builds checked locally. Publication requires confirmation for this release.

## 2026-12-20 — Phase 3 reliability follow-up

Added a seven-day hosted admin dashboard, UTC backup checks in the hourly workflow, a staging-only recovery command and license metadata tests. Fixed three Creative Commons HTTP links. All 83 records without a standalone license URL carry a Public domain label. Metadata checks do not verify rights.

Passed 19 Python, 8 frontend and 8 Worker tests. Hosted Vue build and worker syntax passed. Chromium with stubbed APIs passed at 360 and 1280 pixels including a missing-backup warning. Recovery used synthetic data only. No production database changes, domain connection, Search Console verification, external backup destination, GitHub push or deployment in this follow-up.

## 2026-12-20 — Phase 2 and 3 release candidate

Approved public main and free hosted release. Built separately installable Android 1.2.0 with test signing and local favorites. APK signature schemes v2 and v3 verified. Rechecked 19 Python, 8 JS and 8 worker tests plus hosted Chromium smoke checks. Fixed a race in the Android browser test by waiting for the Saved state before restarting. Offline checks include Fight Lab and historical model results. No physical device check or migration of local favorites.
