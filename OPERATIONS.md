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
