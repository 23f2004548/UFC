# Learn by following one fighter

Start both servers using README.md. Each day has one small exercise. Try predicting the result before changing anything. Use the fictional fixtures and keep experiments local. Frontend filenames below are relative to frontend/app and Python files to backend.

## Days 1–7 · Vue

1. Open main.js. Find the element with id app in frontend/index.html. Vue mounts the application there.
2. In Home.vue find v-for. Change the leaders slice from five to three, count the rows and restore it.
3. Switch divisions. In JavaScript, division.value reads a ref. In the template Vue unwraps division for you.
4. Follow the fighter prop into FighterRow.vue and the save event back to Rankings.vue. Which component owns the click?
5. Find onMounted in Profile.vue. Reload a profile and watch the request appear in the browser Network panel.
6. Read useDelay in store.js. Change 220 to 1000 locally and observe the search delay. Restore 220.
7. Follow the home card link. Compare the event slug in the URL with the first upcoming event in Pinia.

## Days 8–14 · Pages

8. Read the routes in main.js. Sketch the path from Overview to Rankings.
9. Open /fighters/ari-vale and /fighters/ren-ito. Find where route.params.slug selects data.
10. Compare page titles and description tags. They update in the browser. View source to see why a crawler without JavaScript sees only the initial metadata.
11. Inspect /api/fighters/ari-vale. Find source and the first fight in history.
12. Resize Events to 360px. The md:grid-cols-2 utility becomes a single column below its breakpoint.
13. Compare /events/card-15 with /events/card-16. Find the conditional that distinguishes results from scheduled fights.
14. Reload an event URL. Trace how app.vue waits for the store before rendering the route.

## Days 15–21 · State

15. Locate the people getter in store.js. Why is finding a fighter by slug easier with this object than with an array?
16. Search for North, then India, then choose Flyweight. Explain how both filters apply.
17. Type quickly. In useDelay, find where a previous timer is canceled.
18. Open Analytics. Change the metric and predict which bar should be longest.
19. Throttle local requests in developer tools. Look for the loading placeholder and status message.
20. Stop Flask, reload, restart Flask and choose Try again.
21. Compare career and UFC-only totals. Ari has four regional wins before the UFC fights.

## Days 22–28 · Flask

22. Open app.py. Find the Flask app, database setup and first GET handler.
23. Visit /api/fighters?size=2&page=2. Two rows are returned even though total counts the whole roster.
24. Request /api/fighters/missing. Observe the HTTP 404 and JSON error.
25. Try /api/fighters?size=0. Find the validation that returns HTTP 400.
26. Read test_accounts in test_app.py. Identify create, read, update and delete operations on a temporary fighter.
27. Separate responsibilities in your notes. app.py handles HTTP, services.py computes totals and repository.py loads rows.
28. Run the Python tests. Change one expected count in a local test, read the failure, then restore it.

## Days 29–35 · SQL

29. Draw Fighter → Fight ← Event. Each bout has two fighter references. Round stores one row per corner per round.
30. Follow OPERATIONS.md for PostgreSQL or use SQLite for the query exercises.
31. In a disposable database start a transaction, insert one unranked fighter, update its nickname, delete it, and roll back. Use the field names in models.py.
32. Explain why Favorite uses both account and fighter as its primary key.
33. Run the read-only query below. It returns Ari's completed appearances in date order.
34. Use EXPLAIN on the query. Compare the filter columns with the indexes in models.py. Small tables may use scans.
35. Find DATABASE_URL in app.py. Explain why a database password must never appear in frontend code.

```sql
SELECT e.day, e.promotion, f.red, f.blue, f.result
FROM fight AS f JOIN event AS e ON e.slug = f.event
WHERE (f.red = 'ari-vale' OR f.blue = 'ari-vale')
  AND f.result <> 'scheduled'
ORDER BY e.day DESC;
```

## Days 36–42 · SQLAlchemy

36. Match each column in the SQL query to a model attribute.
37. Inspect migrations/versions. Read upgrade and downgrade. Only run upgrade on your working data.
38. In services.py, see how a red-corner win becomes a blue-corner loss.
39. Find the event join in repository.py. Explain why newest-first ordering matters for streaks.
40. Request pages 1 and 2 with size=3. Check that no fighter repeats across those pages.
41. Combine division=Lightweight with q=North. Then change the division to Flyweight.
42. Trace a round from the database through snapshot to the expandable history table.

## Days 43–49 · Imports

43. Read the provider comparison in OPERATIONS.md. Distinguish a fight result from a delayed round breakdown.
44. Follow fetch in ingest.py. The default path generates fixtures in a worker thread.
45. Locate the paired-round check. Explain why one missing corner makes defensive rates unreliable.
46. Run the optional sync interval from OPERATIONS.md twice and stop with Ctrl+C.
47. Find CACHE_KEY. Describe when a cached response expires and when a write invalidates it.
48. With Redis configured, read TTL roundbook:season:v1 after opening Rankings. The lifetime starts at 60 seconds.
49. Run test_sync_idempotent and test_bad_feed_rolls_back. Verify that repeat imports preserve row counts.

## Days 50–56 · Accounts

50. Follow registration to generate_password_hash. Only a hash belongs in the account table.
51. Compare the session response before and after login. Do not share cookies or CSRF values.
52. Save a fighter, reload and remove it. Watch the PUT and DELETE requests.
53. Read the admin check. A username or a submitted admin flag cannot grant privileges.
54. Register a local test account. Check the username and password requirements in Account.vue and app.py.
55. Refresh while signed in, then sign out. Explain why a saved favorite is separate from a browser session.
56. Run test_accounts. Identify the checks for missing CSRF, anonymous access and non-admin writes.

## Days 57–63 · Replay

57. Open Replay and inspect the WebSocket connection in the Network panel.
58. Compare local broadcasting with Redis mode in OPERATIONS.md. Use one shared producer.
59. Read replay in services.py. Find which totals are used to generate each fictional commentary line.
60. Compare two tabs. Each frame contains the current sequence so a late subscriber can catch up.
61. Go offline briefly using browser developer tools, return online and observe reconnection.
62. Find tick in app.py. A new frame becomes available every four seconds.
63. Pause and resume. The resume action jumps to the current moment of the repeating simulation.

## Days 64–70 · Analytics

64. Six landed strikes in 120 seconds gives three strikes per minute. Find the same case in test_metrics.
65. Match the six vertices in Radar.vue to the labels and scales in fighter.js.
66. Explain why zero attempts gives a missing rate instead of zero percent.
67. Add two rounds with different lengths. Divide total strikes by total minutes instead of averaging the two rates.
68. Select a division, scope and metric. Open the leader's profile and check the matching scope.
69. Inspect test_query_count. Five reads retrieve the season without one extra query per fighter.
70. Run both test suites, the production build and the browser checks. Write down what still needs real-world validation before using licensed data.
