# Historical results snapshot · 2026-12-19

Source: [Greco1899/scrape_ufc_stats](https://github.com/Greco1899/scrape_ufc_stats/tree/32a944381ee622963a979cc40fa6a9c12d401f4e), compiled from UFCStats. The upstream repository's GPL v3 [license](LICENSE) is included here. The files are losslessly compressed copies of ufc_event_details.csv and ufc_fight_results.csv. Decompress with gzip -dk or Python gzip. No live requests, keys or scraping required. This is an independent historical snapshot.

- Event CSV Git blob: 073dcd6df65e067d8e6e29721e98b2ab7a58b064
- Fight CSV Git blob: 9b56880272b8fa882928398a231396c26513c441
- Dates: Nov 12, 1993 to Dec 12, 2026. No automatic updates.
- 9,075 source rows. Of these, 25 repeated IDs use alternate names for two Noche UFC events. Two Road to UFC 4.6 bouts lack matching event metadata. The archive retains 9,048 distinct fight IDs from 801 matching events.
- The source represents fighters by name. See history.py for spelling aliases and the split between the two Bruno Silvas by division. Name changes, shared names, missing fights and later corrections may still affect records. Fighter entries are not verified unique athlete IDs. Same-day bouts retain source order.
- W, L, D and NC come directly from each side of OUTCOME. Counts are for the included bouts only. The year filter finds fighters active that year and keeps their full archive totals.
- Checks include [UFC 1](https://www.ufc.com/event/ufc-1) and [Khabib's last fight](https://www.ufc.com/news/khabib-nurmagomedov-officially-retires). Individual bout links point to UFCStats.

For a refresh, review upstream changes and terms, pin a new revision, replace the two gzip files, recheck unmatched events and identity exceptions, update coverage tests and restart Flask to rebuild its in-memory index.

## Round data and athlete details

Additional CSVs from the same pinned revision and upstream license are compressed in this directory. Fighter details and physical measurements use the URL as their join key. Ambiguous names are left unmatched. The following are original Git blob IDs.

- ufc_fight_stats.csv · e8f2e0163a99865aa5e0a2aabdb89d1ccf81c2d4
- ufc_fighter_tott.csv · 48e195d5b60c8f26b961c9d5367820d65912a579
- ufc_fighter_details.csv · 11ac0127fdb5e26786725331ddedaa8b787c1b6c

To reconstruct ufc_fight_stats.csv, decompress the four numbered files in order and omit the header on parts 2–4. No rows were changed. The app matches the event, bout and athlete and requires a complete pair per round. A result without a complete breakdown remains visible. Missing control time is unknown. Percentages divide aggregated counts. No denominator means no rate. Individual measurements are source listings and can change. The record book counts bouts by their recorded division. Nonstandard title labels remain distinct when the source lacks a standard weight class.
