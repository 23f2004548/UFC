# UFC statistics platform

Independent learning project. The first page uses fictional data.

## Start in PowerShell

From the extracted ufc-platform folder with Node 24 and Git installed, run

```powershell
git status
cd frontend
npm ci
npm test
npm run build
npm run dev
```

Open the local URL printed by Nuxt. Expect Ari Vale and a mock career record of 12 wins, 2 losses, 1 draw and 0 no contests. Stop the server with Ctrl+C.

## First Vue exercise

Open frontend/app/fighter.js and change the name. Save and watch the heading update.
The file exports a JavaScript object. The script setup block in frontend/app/app.vue imports it.
Vue evaluates {{ fighter.name }} in the template and inserts that property as text.
The style block controls spacing, colors and the grid. The test in frontend/test checks that each count is a nonnegative integer.

Git tracks project history. Run `git log --oneline` to see saved commits. The lockfile records dependency versions for npm ci.
