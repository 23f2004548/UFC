# Operations

## Upgrading existing accounts

Stop the old Flask process first. If your old data is in backend/instance/demo.db, copy it to a new file before starting the new application. From backend in PowerShell run the following once, before the first database upgrade. The command fails if the destination exists, protecting any newer accounts.

```powershell
[System.IO.File]::Copy((Join-Path $PWD "instance/demo.db"), (Join-Path $PWD "instance/roundbook.db"), $false)
.\.venv\Scripts\python.exe -m flask --app app db upgrade
```

Keep the original outside the public repository. For PostgreSQL, back up and restore to a separate database and set DATABASE_URL to its postgresql+psycopg connection URL before upgrading. Migration b90852c14622 preserves the account table and removes the previous season tables, including any manually added fighters and old favorites. Only account and archive_favorite remain as application tables. A rollback requires restoring the backup. New favorites reference historical fighter identifiers.

Use a stable shared SECRET_KEY to preserve sessions across restarts. Without one, Flask generates a temporary signing key. HTTPS_ONLY=1 requires HTTPS for cookies. REDIS_URL optionally provides shared login rate limits. Keep all credentials server-side. Development servers are for local use only. Production requires HTTPS, a WSGI server, SPA routing fallback and /api proxying.

## API

GET /api/history/overview returns the latest archived event cards and roster. GET /api/history/fighters and /api/history/events accept q, year, division and page. Append a fighter slug or event ID to retrieve a profile or card. GET /api/history/fight/59eea37af7efb06c returns a fight with ordered rounds. GET /api/history/leaders returns aggregate record tables. The in-memory snapshot is per process, so restart Flask after a reviewed data refresh.

GET /api/session returns the signed-in user and CSRF token. Send that token in X-CSRFToken with the same cookie when writing. POST /api/auth/register, /api/auth/login and /api/auth/logout manage the session. PUT and DELETE /api/favorites/SLUG manage saved profiles.

The schedule and news links in frontend/app/editorial.js and rankings in frontend/app/rankings.json are manually maintained snapshots from [UFC events](https://www.ufc.com/events), [news](https://www.ufc.com/news) and [rankings](https://www.ufc.com/rankings). Update dates and confirm names against the archive before changing them. The historical record book is computed independently.

## Phase 2 and 3 release checks

Use Bash from the root with backend dependencies active and Node 24. Install the frontend packages first with `(cd frontend && npm ci)`. Use a clean output directory for the hosted worker.

```bash
python backend/backtest.py
(cd backend && python -m unittest)
(cd frontend && npm test && VITE_CLOUD=1 VITE_PUBLIC_ARCHIVE=1 VITE_BUNDLED_SHA="$(cat ../backend/archive/release.txt)" npm run build)
python backend/export_public.py
node --test hosting/worker.test.mjs
node hosting/build.mjs cloud-dist/worker
PUBLIC_DIR=frontend/dist python tests/lab.py
```

The browser test needs Playwright and Chromium. Set CHROMIUM to your executable if required. Expect the model report to show the archive date, correct picks and Brier score. The browser test prints 360 passed and 1280 passed. Training groups fights by date before updating weights. If a later fight is edited, the estimates for earlier fights stay unchanged.

### Hosted service

Deploy the generated worker with hosting/drizzle migrations in journal order behind the existing identity gateway. Use PUBLIC_ORIGIN during worker generation for an already connected custom domain. Set VITE_GOOGLE_VERIFICATION before building Vue for Google's public HTML tag. Verify site ownership separately and submit /sitemap.xml. The hosted hash router exposes one canonical homepage. Do not submit fragment URLs as separate pages.

The admin round desk publishes the latest confirmed status per listed date. Check the official link first. Rebuild after refreshing schedules or archives. Retain concluded fixtures in editorial.js for season scoring. The worker prioritizes the matching bundled result over a manually confirmed winner. The hosted league uses anonymous aggregate standings. Local Flask and offline editions have read-only matchup cards.

The /api/health check reads the hosted database. The uptime workflow checks it and the homepage hourly once enabled. GitHub Actions failure notification delivery depends on repository settings. Inspect daily_metric totals in Data desk. Counters measure views and uncaught errors, not unique visitors.

The first session or health GET per UTC day schedules a database snapshot. Check daily_snapshot.day regularly. Each private JSON record stores favorites, picks, hidden portraits and corrections. To recover, use a separate private staging database, apply the migrations, load each array into its matching table in the column order in hosting/worker.mjs, and compare counts before approving any production changes. Snapshots share the database failure domain. Arrange independent protected backups before relying on disaster recovery. Never upload database records as public workflow artifacts.

Image inventory review found 613 source pages, author entries and license labels. 83 entries have no separate license URL. Verify terms on the linked file pages before reuse. This check does not establish reuse rights. Review the privacy text and supply a private contact channel before a broader rollout.

### Recovery drill and operations dashboard

The hosted Data desk shows a seven-day view of recorded activity and snapshot availability. The hourly workflow uses the repository variable PUBLIC_ORIGIN when set. Use the HTTPS origin without a trailing slash. The health request waits for today's UTC snapshot and returns 503 for a missing or malformed copy. An available copy alone does not prove recovery will work.

Use the following drill in Bash at the repository root to check restoration. The first command runs on synthetic data. For a private drill export just one daily_snapshot.payload JSON object into protected storage outside the repository. Keep account identifiers private. The second command requires that private file and a new destination.

```bash
(cd backend && python -m unittest test_restore_snapshot)
python backend/restore_snapshot.py "$HOME/private/roundbook-snapshot.json" "$HOME/private/staging.sqlite"
```

Expect two passing tests and then counts for favorites, picks, hidden portraits and edits. Compare against the selected snapshot. The command refuses to overwrite existing files. It never writes to the hosted database. Store independent copies separately from the service. The dashboard never downloads private payloads.
