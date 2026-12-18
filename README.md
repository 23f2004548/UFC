# Roundbook · MMA statistics

The opening page is a searchable UFC archive with 9,048 bouts, 801 events and 2,794 fighter entries from November 1993 through December 12, 2026. This independent Vue and Flask project uses a [bundled UFCStats snapshot](backend/archive/README.md). There is no live feed. Search for Khabib Nurmagomedov, open UFC 254, then follow the opponent link. The 13 wins shown are UFC-only. Results from other promotions are excluded.

Open /history/fighters or /history/events. Search by name or event city, select a year and open a row for details. Flask serves /api/history/fighters and /api/history/events with q, year and page parameters. For example, /api/history/fighters/jon-jones returns individual results, including the no contest. The archive works without a database import.

**Demo season** opens /demo. The separate practice pages use fictional rankings, analytics, accounts with saved demo fighters and simulated commentary. The following exercises use this mode.

Start on the overview, switch divisions, search for North in Rankings and open Ari Vale. Compare the 12–2–1 career record with 8–2–1 in UFC only. Expand a fight to see each round. Use Analytics to compare rates, or Replay to follow simulated commentary. An account is optional for saving fighters.

## Windows quick start

Use Git, Python 3.12 and Node 24. In PowerShell, clone once if you don't have a checkout.

```powershell
git clone https://github.com/23f2004548/UFC.git
cd UFC
```

Open two terminals in the UFC root. The default uses SQLite in backend/instance and one in-process replay producer. No API key, Docker or database installation needed.

### Terminal 1 · Flask

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app db upgrade
.\.venv\Scripts\python.exe -m flask --app app sync
.\.venv\Scripts\python.exe app.py
```

Expect “Demo season synchronized” and a local server on port 5000. Keep this terminal open. Check [the profile response](http://127.0.0.1:5000/api/fighters/ari-vale). On later launches, run the last command again. Apply migrations after schema changes.

### Terminal 2 · Vue

```powershell
cd frontend
npm ci
npm run dev
```

Open the local address printed by Vite, usually [localhost:5173](http://localhost:5173). Vite forwards /api and /socket.io to Flask. Press Ctrl+C in each terminal to stop. A fresh Flask process uses a new signing key by default, so sign in again after restarting. Saved accounts and favorites remain in the database.

## Learn the code

Read [the 70 short exercises](LEARN.md) in order or start with a feature. The first path to trace is frontend/app/Profile.vue → frontend/app/fighter.js → backend/app.py → backend/services.py → backend/repository.py. The request moves toward the database, and the response returns JSON that Vue renders.

- Vue Router selects pages. Pinia shares the roster, schedule and current account. Vue refs hold page-specific filters. Tailwind utilities and app/style.css handle layout.
- Flask exposes GET /api/fighters?q=North&division=Lightweight&page=1&size=10, /api/fighters/ari-vale, /api/events and /api/events/card-15. Page size accepts 1–100. Source is mock.
- GET /api/session returns a CSRF token. Send it as X-CSRFToken with the same cookie on writes. POST /api/auth/register and /api/auth/login take username and password. POST /api/auth/logout clears the session. PUT or DELETE /api/favorites/ari-vale changes the signed-in user's favorites.
- From backend, a local operator can run `.\.venv\Scripts\python.exe -m flask --app app promote USERNAME` for their own registered account. Admin PUT /api/fighters/SLUG accepts name, division, country, nickname and stance. DELETE removes an unlinked fighter. Imported rankings and fight participants are protected. The account test demonstrates the full API flow.
- Streaks follow the most recent consecutive results, skip NC and stop when the result changes. All completed bouts with stats contribute to rates. Accuracy divides total landed by total attempted. Strikes per minute divide total landed by recorded seconds and multiply by 60. Rates with zero denominator display a dash.

## Verify

From backend run `.\.venv\Scripts\python.exe -m unittest -v` for 13 tests covering the archive and isolated SQLite demo. From frontend run `npm test` and `npm run build` for three JavaScript tests and the production assets in dist.

Optional browser test from the project root with both development servers running and a disposable demo database. It creates a random test account.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install playwright
.\backend\.venv\Scripts\python.exe -m playwright install chromium
$env:APP_URL = "http://localhost:5173"
.\backend\.venv\Scripts\python.exe tests/browser.py
```

Expect OK lines for desktop and mobile routes. See [operations](OPERATIONS.md) for PostgreSQL, Redis, scheduled imports and data sources. See [project memory](MEMORY.md) for scope and limits.
