import test from "node:test";
import assert from "node:assert/strict";
import { answer, leaders, neighbors } from "../app/insights.js";
const raw = ["A", "B", "C"].map((name, i) => ({
  id: name,
  name,
  bouts: 6,
  measured: 6,
  wins: 3,
  ko: 1,
  sub: i,
  td: 2,
  kd: 2,
  sig: 20,
}));
const rows = leaders(raw, [
  { winner: "A", belt: "Heavyweight" },
  { winner: "C", belt: "BMF" },
]);
test("title scoring excludes BMF and credits finishes", () =>
  assert.equal(rows[0].points, 12));
test("style neighbors exclude self and incomplete data", () => {
  assert.deepEqual(
    neighbors([...rows, { ...rows[0], id: "D", measured: 2 }], "A").map(
      (r) => r.id,
    ),
    ["B", "C"],
  );
});
test("archive questions only answer supported metrics", () => {
  assert.match(answer("Who has the most submissions?", rows), /C · 2/);
  assert.match(answer("Who will win?", rows), /Try/);
});
import portraits from "../app/portraits.json" with { type: "json" };
test("portrait entries include provenance and license references", () => {
  for (const [id, photo] of Object.entries(portraits)) {
    assert.ok(photo.artist?.trim() && photo.license?.trim(), id);
    assert.equal(new URL(photo.page).hostname, "commons.wikimedia.org", id);
    if (photo.license !== "Public domain")
      assert.equal(new URL(photo.licenseUrl).protocol, "https:", id);
  }
});
