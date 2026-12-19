<script setup>
import { defineAsyncComponent } from "vue";
const RankGraph = defineAsyncComponent(() => import("./RankGraph.vue"));
const showGraph = ref(false);
import { computed, ref } from "vue";
import { api, score } from "./fighter";
import rankings from "./rankings.json";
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
const system = ref("media");
const selected = ref("Men's Pound-for-Pound");
const edition = ref("");
const past = computed(() =>
  (rankings.history || []).filter((h) => h.system === system.value),
);
const snapshot = computed(
  () =>
    past.value.find((h) => h.updated === edition.value) ||
    rankings[system.value],
);
const choices = computed(() =>
  Object.keys(snapshot.value.lists).filter(
    (title) => title.startsWith("Women's") === (section.value === "Women"),
  ),
);
function resetList() {
  edition.value = "";
  if (!choices.value.includes(selected.value))
    selected.value = choices.value[0];
  query.value = "";
}
const list = computed(() => {
  const rows = leaders.value
    ? [...(tables.value?.[division.value] || [])].sort(
        (a, b) =>
          b[metric.value] - a[metric.value] || a.name.localeCompare(b.name),
      )
    : snapshot.value.lists[selected.value].map((row) => ({
        ...s.people[row.id],
        ...row,
      }));
  let rank = 1;
  return rows
    .map((f, i) => {
      if (!leaders.value) return f;
      if (i === 0 || rows[i - 1][metric.value] !== f[metric.value])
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
  if (!leaders.value) resetList();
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
  <details class="rank-details" @toggle="showGraph ||= $event.target.open">
    <summary>Explore historical rankings</summary>
    <RankGraph v-if="showGraph" />
  </details>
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
  <template v-if="!leaders">
    <div class="controls">
      <label
        >Ranking system<select v-model="system" @change="resetList">
          <option value="media">UFC Media</option>
          <option value="meta">UFC Meta</option>
        </select></label
      >
      <label v-if="past.length"
        >Edition<select v-model="edition">
          <option value="">Latest</option>
          <option v-for="h in past" :key="h.updated">{{ h.updated }}</option>
        </select></label
      >
      <label
        >Division<select
          aria-label="Division"
          v-model="selected"
          @change="query = ''"
        >
          <option v-for="d in choices" :key="d" :value="d">
            {{ d.includes("Pound-for-Pound") ? "Pound-for-pound (P4P)" : d }}
          </option>
        </select></label
      >
    </div>
    <h2>{{ selected }}</h2>
    <p>
      <a :href="rankings.source">UFC {{ system }} rankings ↗</a> · Updated
      {{ snapshot.updated }} · Checked {{ rankings.checked }}
    </p>
    <p v-if="system === 'meta'">
      For pound-for-pound rankings, choose UFC Media.
    </p>
    <p>NR = previously unranked · UFC records through {{ s.coverage.last }}</p>
  </template>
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
      :class="{ champion: r.rank === 'C' }"
      ><strong
        ><span class="rank-no"
          ><span v-if="r.rank === 'C'" aria-label="Champion">C</span
          ><template v-else>{{ r.rank }}</template></span
        ><Portrait :id="r.id" :size="44" /><span
          >{{ r.name }}<small v-if="r.rank === 'C'">Champion</small
          ><small v-else-if="r.change">{{ r.change }}</small></span
        ></strong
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
<style scoped>
.champion {
  background: #fff8e5;
  border-left: 4px solid #bf8d23;
}
.cardline small {
  display: block;
  color: #555;
}
.rank-no {
  flex-shrink: 0;
}
.cardline b {
  white-space: nowrap;
}
</style>
