# Learn the app by tracing UFC 254

1. Open Fighters and search for Khabib Nurmagomedov. His 13–0–0 record covers UFC appearances. Look at backend/history.py to see how W, L, D and NC are counted per side.
2. Open Stats on the Justin Gaethje fight. In the Network panel inspect /api/history/fight/59eea37af7efb06c. The two entries in each round follow the same order as the two athlete IDs.
3. Select Round 1. The first athlete landed 23 of 60 significant strikes. Select Total to see 26 of 80. In frontend/app/Fight.vue a computed value chooses the appropriate pair.
4. In backend/stats.py inspect total. Add the numerators and denominators separately before dividing. This weights each attempt equally. A missing denominator produces an unavailable rate.
5. Compare the two profiles. Previous meetings come from the opponent IDs in the first athlete's history. A prior result describes a completed bout only.
6. Select Rankings → Record book → Lightweight. Compare a division total with the fighter’s UFC total. Athletes can compete in multiple divisions. The leaderboard assigns bouts using their recorded division.
7. Sign in, save a fighter and refresh. In backend/app.py follow the favorite request through the account check, archive lookup and database write.
8. Run the test commands in README.md. The aggregate test reconciles leaderboard rows with individual fighter records. Add a test for your favorite athlete using an independently verified UFC result.
