# Roundbook · UFC results and statistics

An independent Vue 3 and Flask sports desk. The home page follows the latest **archived** event. The score strip links to fight centers. Explore the archive from November 1993 through December 12, 2026.

- **Results** includes 801 events, 9,048 bouts and round breakdowns for 9,025 bouts. Open Stats on an event or fighter page to switch between totals and individual rounds.
- **Fighters** supports name, nickname, division and year filters. Records are UFC-only. Profiles show measurements where available, recent form and finish types.
- **Compare** displays two profiles side by side with prior meetings. **Rankings** separates UFC Media and Meta divisional rankings and Media pound-for-pound lists from the statistical record book.
- **News** and **Schedule** contain selected UFC.com links and announced events reviewed December 19, 2026. Check the official pages for changes. There is no live feed.
- **Sign in** to save real fighter profiles. Browsing is public.

## Run locally on Windows

Use Python 3.12, Node 24 and Git. Open two PowerShell windows from the project root. To update an existing clean checkout run `git pull --ff-only origin main`.

### Terminal 1 · Flask

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app db upgrade
.\.venv\Scripts\python.exe app.py
```

By default this creates backend/instance/roundbook.db. If you want to retain accounts from the previous local version, **read [the upgrade instructions](OPERATIONS.md) before running db upgrade**. For existing configured databases, the migration removes the old season tables and their bookmarks. Back up first. No data import command is required.

### Terminal 2 · Vue

```powershell
cd frontend
npm ci
npm run dev
```

Open the address printed by Vite, typically [localhost:5173](http://localhost:5173). The first request indexes compressed data and may take several seconds. Stop both processes with Ctrl+C.

## Verification

Run `.\.venv\Scripts\python.exe -m unittest -v` in backend. Run `npm test` and `npm run build` in frontend. For browser checks use a disposable database. With both servers running, install Playwright in the test environment, run `python -m playwright install chromium`, set `$env:APP_URL = "http://localhost:5173"` and run `python tests/browser.py` from the project root. The test creates an account.

[Learning walkthrough](LEARN.md) · [Data provenance](backend/archive/README.md) · [Operations](OPERATIONS.md) · [Progress](MEMORY.md)

## Portraits and event art

The circular image before each name is keyed by the archive fighter ID. The [photo manifest](frontend/app/portraits.json) maps 562 entries to Wikimedia Commons photos, including 77 bundled thumbnails and 485 remote images. Matches use article names and MMA descriptions, so a photo may need correction. The other 2,232 entries show initials. Initials also remain visible if a remote image fails. External thumbnails load directly from Wikimedia when needed.

Visit /credits for searchable photographer credits, file pages and licensing. Images retain the licenses specified per file, including attribution and share-alike terms where applicable. Display crops and resized thumbnails are identified there. The original generated arena illustration is shared across event banners and does not represent a particular venue or official poster.

To add a photo you have permission to use, place it at frontend/app/headshots/FIGHTER-ID.webp and restart Vite. Use a square portrait, with the filename matching the fighter's URL slug. Add any required credit and license to the credits page before publishing. Local overrides take precedence over the supplied portrait.

### Refresh UFC rankings

On /rankings choose Men or Women, then a division. UFC Media also offers pound-for-pound (P4P), which compares fighters across weight classes. Both pages use the same dated snapshot. Filtering preserves published ranks because each row stores its own rank. The separate record book calculates positions from historical results.

From the repository root in Bash with the backend environment active, run

```bash
python -m pip install beautifulsoup4==4.13.5
python backend/refresh_rankings.py /path/to/permitted-export.html
cd frontend
npm test && npm run build
```

Use only a permitted local export. The importer retains up to 12 previous editions across Media and Meta and rejects older dates. Review changes to frontend/app/rankings.json before publishing. If a new athlete has no archive match or list sizes change, review the source and update the archive or parser before retrying. There is no automatic refresh.

### Explore the update

From a profile, change Fight trends from significant strikes to takedowns. Each bar links to its original bout. A missing measurement appears as a dash. Compare uses four percentage axes and hides a polygon if an axis is missing. My fighters collects in-app notices for results, announced fights and rank movement. The schedule counts down to five announced main cards, using the published Eastern times converted to your device time zone. Recorded rounds are final. Official coverage opens externally.

### Refresh and deployment

The results workflow checks the GPL archive on Sunday, Monday and Thursday at 09:37 UTC and supports manual runs. It validates a single upstream revision in a temporary directory before committing data. If validation or tests fail, the published Git branch stays unchanged. The source revision and check date are in backend/archive/revision.json. Run the following in Bash with the backend environment active to validate the existing snapshot without downloading anything.

```bash
python backend/update_archive.py backend/archive
(cd backend && python -m unittest)
(cd frontend && npm test && npm run build)
```

The Dockerfile serves Vue and Flask together. Mount persistent storage at /data and supply SECRET_KEY from the hosting environment with HTTPS enabled. The separate static build exports only public statistics and saves favorites locally. To reproduce it after installing dependencies, run

```bash
(cd frontend && VITE_PUBLIC_ARCHIVE=1 npm run build)
python backend/export_public.py
python -m http.server 8080 --directory frontend/dist
```

Open http://localhost:8080/ in a modern browser. Republish frontend/dist after archive changes. GitHub updates alone do not refresh the static host.

## Mobile and Phase 2

The [public app](https://roundbook-ufc.ornatesesame512.chatgpt.site) supports home-screen installation. A bottom tab bar and More menu appear at phone widths. Use My fighters to sign in with ChatGPT for cloud favorites. Guests use browser storage. Guest and signed-in lists are separate. Dark mode is remembered on the device.

The Android edition packages the same Vue UI, offline archive and 77 embedded thumbnails in a WebView. It keeps favorites on the device. Online portraits and external links need a connection. Use Android 8+ with an updated Android System WebView. There is no Play Store listing. The initial APK is test-signed. For future releases use your own stable signing key kept outside Git. Replacing a test build signed with a different key requires uninstalling it, which clears local favorites.

### Build Android in Bash

Install frontend and backend dependencies as above. Use JDK 21, Android platform 35, Android Build Tools 35, zip, and an existing private single-key keystore. Run from the repository root with the Python environment active.

```bash
export SDK_JAR="$ANDROID_HOME/platforms/android-35/android.jar"
export BUILD_TOOLS="$ANDROID_HOME/build-tools/35.0.0"
export KEYSTORE="$HOME/roundbook.p12"
read -rs -p "Keystore password " STORE_PASS
export STORE_PASS
bash mobile/build.sh
unset STORE_PASS
```

Expected output includes Roundbook.apk and successful APK verification. An optional ECJ environment variable can point to the Eclipse compiler JAR instead of using javac. Run CHROMIUM=/path/to/chromium python tests/mobile.py with Playwright installed to check the APK's bundled pages. This exercises the web UI without emulating the Android OS.

### Data and controls

- Fight atlas uses [Natural Earth land](https://www.naturalearthdata.com/) and approximate host-country markers. Search by fighter to see where they competed. The map does not infer birthplace.
- Profile charts use [TidyTuesday / fightr weekly data](https://github.com/rfordatascience/tidytuesday/tree/main/data/2026/2026-07-07) through June 16, 2026. Pass ufc_rankings_dataset.csv to python backend/build_ranks.py to rebuild. Missing weeks are gaps. Name matching can miss aliases. Championship results use the recorded title designation. Defense streaks are selected historical examples, separate from results.
- Public hosting uses a Worker and D1. Build with VITE_PUBLIC_ARCHIVE=1 VITE_CLOUD=1 npm run build from frontend, then python backend/export_public.py and node hosting/build.mjs from the root. Use the hosting gateway identity headers only behind the trusted gateway. The DB binding uses hosting/drizzle. Set ADMIN_USER_ID to a verified site-scoped user ID in server configuration for portrait review. No visitor becomes admin by default. Flask uses its existing admin flag. The /admin dashboard hides and restores portraits and reports data coverage.
- The workflow publishes tested public statistics to the roundbook-data branch and records the exact revision in backend/archive/release.txt. On fresh loads the hosted app checks that pointer and uses one snapshot for all pages. The bundled export is used if the release cannot be selected. New features, ranking imports, schedule changes and APK updates require a rebuild.
