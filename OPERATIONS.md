# Running the optional services

## PostgreSQL and Redis

For local study, use the README first. To test PostgreSQL and Redis instead, use an existing local database and cache or create isolated services with the following optional PowerShell example using Docker Desktop. The commands bind only to loopback. Run them from backend after installing Python dependencies and stopping the default server. Use a new database. These commands do not copy SQLite accounts.

```powershell
$env:POSTGRES_PASSWORD = .\.venv\Scripts\python.exe -c "import secrets;print(secrets.token_hex(24))"
docker run -d --name roundbook-pg -e POSTGRES_PASSWORD -e POSTGRES_DB=roundbook -p 127.0.0.1:5432:5432 postgres:16
docker run -d --name roundbook-cache -p 127.0.0.1:6379:6379 redis:7
docker exec roundbook-pg pg_isready -U postgres
```

Wait for “accepting connections”. Keep the generated database password in a password manager for subsequent sessions. Use dedicated credentials outside local testing.

```powershell
$env:DATABASE_URL = "postgresql+psycopg://postgres:$($env:POSTGRES_PASSWORD)@127.0.0.1:5432/roundbook"
$env:REDIS_URL = "redis://127.0.0.1:6379/0"
$env:SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets;print(secrets.token_hex(32))"
.\.venv\Scripts\python.exe -m flask --app app db upgrade
.\.venv\Scripts\python.exe -m flask --app app sync
$worker = Start-Process .\.venv\Scripts\python.exe -ArgumentList '-m','flask','--app','app','broadcast' -PassThru
.\.venv\Scripts\python.exe app.py
```

After stopping Flask use `Stop-Process -Id $worker.Id` and `docker stop roundbook-pg roundbook-cache`. Reuse the containers with docker start. Keep secrets out of Git. Configure a stable shared SECRET_KEY for persistent sessions across processes and HTTPS_ONLY=1 behind HTTPS. Use the same environment in each process.

## Data path

- The default asynchronous adapter generates the repeatable demo in fixtures.py. To test with a trusted HTTPS source, set DEMO_FEED_URL to a full JSON snapshot matching fixtures.season(). Optional DEMO_FEED_KEY is sent as a server-side bearer token. The adapter expects fictional data in this project's schema. It does not parse commercial provider responses.
- From backend run `.\.venv\Scripts\python.exe -m flask --app app sync --interval 300` in a dedicated process with the same environment to repeat imports every five minutes. Run a single scheduler. Stop with Ctrl+C. Missing or invalid input triggers an error and the next interval retries. Clear DEMO_FEED_URL to return to fixtures in a fresh database.
- Tables are keyed by slug or composite identifiers. Keep historical IDs stable, supply complete paired rounds, and append new dated ranking snapshots. The importer does not delete obsolete rows. In-place swaps of unique rank positions can violate constraints. Failed DB writes roll back. The full season fits in memory for this demo. Five ordered reads supply the dashboard, with a 60-second Redis cache invalidated after successful writes. At larger scale move filtering and pagination into SQL and partition caches by event or fighter.
- Socket.IO clients join the replay room with watch. Each frame contains the current commentary up to a four-second clock tick. Reconnecting requests the current frame. In Redis mode one broadcast worker publishes across processes. Without Redis the first watcher starts the local producer. This is a looping reconstruction from round totals. Commentary order within each round is invented.
- Use a production WSGI server with WebSocket support, TLS, appropriate proxy settings and a SPA history fallback before deploying. Restrict DB and cache access. The local server is for development. Cross-worker load, outage recovery, SEO indexing and production account recovery have not been tested.

## Data source review · 19 December 2026

| Option | Coverage and timing | Access limits |
|---|---|---|
| Local demo | 12 fictional athletes, 17 cards, 90 completed fights and 12 scheduled fights | No external calls or provider fees |
| [Sportradar MMA](https://developer.sportradar.com/mma/reference/mma-overview) | UFC event coverage including live data. Confirm historical depth and exact fields with the provider. | [Trial guide](https://developer.sportradar.com/getting-started/docs/make-your-first-call) describes account-specific rate limits. Production price and publishing rights unverified. |
| [SportsDataIO MMA](https://sportsdata.io/developers/workflow-guide/mma) | Schedules, results and fight history. [Round statistics](https://sportsdata.io/developers/api-documentation/mma) arrive after a fight. Confirm archival coverage. | Request a quote, call limits, storage terms and permission to redistribute. |

No commercial integration, trial account, scraping or paid service was activated. Before changing the UI labels, confirm rights, map identifiers and result revisions, and measure actual delays.
