<script setup>
import { computed, ref } from "vue";
import { api, score } from "./fighter";
import { p4p } from "./editorial";
import { useSeason } from "./store";
const s = useSeason(),
  section = ref("Men"),
  tables = ref(null),
  division = ref("All divisions"),
  metric = ref("wins"),
  query = ref(""),
  error = ref("");
const labels = {
  wins: "Wins",
  bouts: "Bouts",
  ko: "KO / TKO wins",
  sub: "Submission wins",
  sig: "Significant strikes landed",
  td: "Takedowns landed",
  kd: "Knockdowns",
};
const leaders = computed(() => section.value === "Record book");
const list = computed(() => {
  const rows = leaders.value
    ? [...(tables.value?.[division.value] || [])].sort(
        (a, b) =>
          b[metric.value] - a[metric.value] || a.name.localeCompare(b.name),
      )
    : p4p[section.value].map((id) => s.people[id]);
  let rank = 1;
  return rows
    .map((f, i) => {
      if (
        !leaders.value ||
        i === 0 ||
        rows[i - 1][metric.value] !== f[metric.value]
      )
        rank = i + 1;
      return { ...f, rank };
    })
    .filter(
      (f) =>
        f.name.toLowerCase().includes(query.value.trim().toLowerCase()) &&
        (!leaders.value || f[metric.value] > 0),
    )
    .slice(0, 50);
});
async function choose(t) {
  section.value = t;
  query.value = "";
  error.value = "";
  if (leaders.value && !tables.value)
    try {
      tables.value = await api("history/leaders");
    } catch (e) {
      error.value = e.message;
    }
}
</script>
<template>
  <h1>Rankings</h1>
  <div class="tabs">
    <button
      v-for="t in ['Men', 'Women', 'Record book']"
      :key="t"
      :aria-pressed="section === t"
      @click="choose(t)"
    >
      {{ t }}
    </button>
  </div>
  <p v-if="!leaders">
    UFC pound-for-pound top 15 · December 2026 snapshot ·
    <a href="https://www.ufc.com/rankings">All current divisions ↗</a>
  </p>
  <p v-else>
    Historical totals by bout division through {{ s.coverage.last }}.
    Statistical counts include measured bouts only. Ties share a rank. Up to 50
    matches.
  </p>
  <div class="controls">
    <input
      type="search"
      v-model="query"
      aria-label="Find a ranked fighter"
      placeholder="Find a fighter"
    />
    <template v-if="leaders">
      <label
        >Division<select v-model="division">
          <option v-for="d in Object.keys(tables || {}).sort()" :key="d">
            {{ d }}
          </option>
        </select></label
      >
      <label
        >Statistic<select v-model="metric">
          <option v-for="(l, k) in labels" :key="k" :value="k">{{ l }}</option>
        </select></label
      >
    </template>
  </div>
  <div class="panel mt-4">
    <div class="caption">
      {{ leaders ? labels[metric] : "UFC record · W–L–D" }}
    </div>
    <RouterLink
      v-for="r in list"
      :key="r.id"
      :to="'/history/fighters/' + r.id"
      class="cardline"
      ><strong
        ><span class="rank-no">{{ r.rank }}</span
        ><Portrait :id="r.id" :size="44" />{{ r.name }}</strong
      >
      <b>{{ leaders ? r[metric] : score(r) }}</b></RouterLink
    >
    <p v-if="!list.length">
      {{
        error ||
        (leaders && !tables ? "Loading records…" : "No matching records.")
      }}
    </p>
  </div>
</template>
