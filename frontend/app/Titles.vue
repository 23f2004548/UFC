<script setup>
import { ref, computed, watch } from "vue";
import { useSeason } from "./store";
const s = useSeason(),
  belt = ref(""),
  q = ref(""),
  filter = ref("All results"),
  limit = ref(20);
const belts = computed(() =>
  [...new Set(s.atlas.titles.map((t) => t.belt))].sort(),
);
import reviewed from "./titleSources.json";
import defenses from "./defenses.json";
const verified = {
  ...Object.fromEntries(
    Object.keys(defenses).map((id) => [
      id,
      {
        value: "Defense",
        source: "https://en.wikipedia.org/wiki/List_of_UFC_champions",
      },
    ]),
  ),
  ...reviewed,
  b35e47f2f58ef026: {
    value: "Defense",
    source:
      "https://www.ufc.com/news/main-card-results-highlights-winner-interviews-ufc-309-jones-vs-miocic",
  },
};
const edit = (t) => s.edits["title:" + t.id] || verified[t.id];
const status = (t) =>
  edit(t)?.value ||
  (t.repeat
    ? "Possible defense"
    : t.winner
      ? "Title win"
      : t.result === "D"
        ? "Draw"
        : "No contest");
const rows = computed(() =>
  s.atlas.titles.filter(
    (t) =>
      (!belt.value || belt.value === t.belt) &&
      t.names.join(" ").toLowerCase().includes(q.value.toLowerCase()) &&
      (filter.value === "All results" || status(t) === filter.value),
  ),
);
watch([belt, q, filter], () => (limit.value = 20));
</script>
<template>
  <h1>Championship history</h1>
  <div class="lab">
    <p>
      Possible defenses are consecutive wins in the same title series.
      Vacancies, stripped titles and weight misses need separate verification.
      Confirmed defenses link to a source.
    </p>
    <div class="grouped">
      <select v-model="belt" aria-label="Belt">
        <option value="">All belts</option>
        <option v-for="b in belts" :key="b">{{ b }}</option></select
      ><input v-model="q" placeholder="Find a fighter" /><select
        v-model="filter"
        aria-label="Result"
      >
        <option>All results</option>
        <option>Defense</option>
        <option>Possible defense</option>
        <option>New champion</option>
        <option>Draw</option>
        <option>No contest</option>
        <option>Title win</option>
      </select>
    </div>
    <small>{{
      s.atlas.error ? "Archive unavailable" : rows.length + " title bouts"
    }}</small>
    <div class="record" v-for="t in rows.slice(0, limit)" :key="t.id">
      <small>{{ t.day }} · {{ t.belt }}</small
      ><RouterLink :to="'/fight/' + t.id">{{ t.names.join(" vs ") }}</RouterLink
      ><strong
        >{{ s.people[t.winner]?.name || "No winner" }} · {{ status(t) }}</strong
      ><a v-if="edit(t)" :href="edit(t).source" target="_blank" rel="noopener"
        >Source ↗</a
      >
    </div>
    <button class="btn" v-if="rows.length > limit" @click="limit += 20">
      Earlier bouts
    </button>
  </div>
</template>
