import test from "node:test";
import assert from "node:assert/strict";
import { record, filter, date } from "../app/fighter.js";
test("career record separates no contests", () => {
  assert.equal(
    record({ wins: 2, losses: 1, draws: 0, noContests: 1 }),
    "2–1–0 (1 NC)",
  );
});
test("search by nickname and division", () => {
  const rows = [
    {
      name: "Ari Vale",
      nickname: "North",
      country: "India",
      division: "Lightweight",
    },
  ];
  assert.deepEqual(filter(rows, " NORTH ", "Lightweight"), rows);
  assert.equal(filter(rows, "India", "Flyweight").length, 0);
});
test("event dates preserve calendar day", () =>
  assert.equal(date("2026-12-12"), "12 Dec 2026"));
