<script setup>
import { computed, ref, onMounted } from "vue";
import { useSeason } from "./store";
import { api } from "./fighter";
import { leaders, neighbors, answer } from "./insights";
import report from "./backtest.json";
import Camps from "./Camps.vue";
import League from "./League.vue";
const s = useSeason(),
  sections = [
    "GOAT",
    "Similar fighters",
    "Ask stats",
    "Model report",
    "Camps",
    "Fan league",
  ];
const tab = ref(sections[0]),
  data = ref(null),
  err = ref(""),
  name = ref("Max Holloway"),
  question = ref("Who has the most submissions?"),
  chat = ref([]);
onMounted(async () => {
  try {
    data.value = (await api("history/leaders"))["All divisions"];
  } catch (e) {
    err.value = e.message;
  }
});
const rows = computed(() => leaders(data.value || [], s.atlas.titles));
const selected = computed(() =>
  rows.value.find(
    (r) => r.name.toLowerCase() === name.value.trim().toLowerCase(),
  ),
);
const similar = computed(() => neighbors(rows.value, selected.value?.id));
function ask() {
  if (!question.value.trim()) return;
  chat.value.unshift([question.value, answer(question.value, rows.value)]);
  question.value = "";
}
const pct = (n) => ((100 * n) / report.total).toFixed(1) + "%";
</script>
<template>
  <section class="insights">
    <div class="hero">
      <small>ROUNDBOOK / ARCHIVE LAB</small>
      <h1>Fight lab</h1>
      <p>
        {{ s.coverage.bouts.toLocaleString() }} fights · Records through
        {{ s.coverage.last }}
      </p>
    </div>
    <div class="switches">
      <button
        v-for="t in sections"
        :key="t"
        :aria-pressed="tab === t"
        @click="tab = t"
      >
        {{ t }}
      </button>
    </div>
    <League v-if="tab === 'Fan league'" />
    <Camps v-else-if="tab === 'Camps'" />
    <div v-else-if="tab === 'Model report'">
      <h2>Historical winner predictions</h2>
      <p>
        Walk-forward test · January 2023 through {{ report.through }} ·
        {{ report.total }} decisive fights
      </p>
      <div class="tiles">
        <div
          v-for="[label, value] in [
            ['Model accuracy', pct(report.hits)],
            ['Win-rate baseline', pct(report.baseline)],
            ['Brier score', report.brier],
          ]"
          :key="label"
          class="panel p-4"
        >
          <small>{{ label }}</small>
          <h2>{{ value }}</h2>
        </div>
      </div>
      <p>
        {{ report.hits }} correct.
        {{
          report.hits <= report.baseline
            ? "The model did not beat the simple baseline."
            : "The model beat the simple baseline."
        }}
        Confidence is a model estimate. Lower Brier scores mean smaller
        probability errors.
      </p>
      <details>
        <summary>How the test works</summary>
        Logistic regression compares prior experience, smoothed win and finish
        rates. It learns after each date. Both fighters need three earlier
        decisive bouts. Exact 50/50 estimates are skipped. The baseline picks
        the higher smoothed win rate and awards half credit for ties.
      </details>
      <h2>Last 30 estimates</h2>
      <RouterLink
        class="line"
        v-for="e in report.examples"
        :key="e.id"
        :to="'/fight/' + e.id"
        ><span
          >{{ e.day }} · {{ s.people[e.pick]?.name }} {{ e.confidence }}%<small
            >Winner · {{ s.people[e.actual]?.name }}</small
          ></span
        ><b>{{ e.pick === e.actual ? "Correct" : "Miss" }}</b></RouterLink
      >
    </div>
    <p v-else-if="err || s.atlas.error" role="alert">
      {{ err || "Title archive unavailable." }}
    </p>
    <p v-else-if="!data || !s.atlas.events.length">Loading statistics…</p>
    <div v-else-if="tab === 'GOAT'">
      <h2>All-time leaderboard</h2>
      <p>
        Roundbook scoring · 2 points per win, 1 extra per KO/TKO or submission,
        5 extra per title win excluding BMF. Longer careers have an advantage.
      </p>
      <RouterLink
        class="line"
        v-for="(r, i) in rows.slice(0, 30)"
        :key="r.id"
        :to="'/fighters/' + r.id"
        ><b>{{ i + 1 }}</b
        ><Portrait :id="r.id" /><span
          >{{ r.name
          }}<small
            >{{ r.wins }} wins · {{ r.ko + r.sub }} finishes ·
            {{ r.crowns }} title wins</small
          ></span
        ><strong>{{ r.points }}</strong></RouterLink
      >
    </div>
    <div v-else-if="tab === 'Similar fighters'">
      <h2>Find a similar style</h2>
      <label>Fighter<input v-model="name" list="pool" /></label
      ><datalist id="pool">
        <option v-for="r in rows" :key="r.id" :value="r.name" />
      </datalist>
      <p>
        Closest per-bout averages for significant strikes, takedowns,
        knockdowns, KO and submission wins. Standardized distance across
        divisions. Lower is closer.
      </p>
      <p v-if="!similar.length">
        Select a fighter with at least five bouts and complete measurements.
      </p>
      <RouterLink
        v-for="r in similar"
        class="line"
        :key="r.id"
        :to="{ path: '/compare', query: { a: selected.id, b: r.id } }"
        ><Portrait :id="r.id" /><span
          >{{ r.name
          }}<small
            >Distance {{ r.distance.toFixed(2) }} · {{ r.bouts }} bouts</small
          ></span
        ><b>Compare →</b></RouterLink
      >
    </div>
    <div v-else>
      <h2>Ask the archive</h2>
      <p>
        Local question matcher for UFC wins, fights, titles, strikes, takedowns,
        knockouts and submissions. Earlier fights may lack strike data.
      </p>
      <form @submit.prevent="ask">
        <input
          aria-label="Statistics question"
          v-model="question"
          maxlength="140"
          required
        /><button class="btn">Ask</button>
      </form>
      <div aria-live="polite">
        <div v-for="([q, a], i) in chat" :key="i" class="panel p-4">
          <small>{{ q }}</small
          ><b>{{ a }}</b>
        </div>
      </div>
    </div>
  </section>
</template>
<style scoped>
.insights {
  max-width: 860px;
  margin: auto;
  padding-bottom: 30px;
}
.hero {
  background: linear-gradient(105deg, #15191f 50%, #42251f);
  color: white;
  border-left: 6px solid #ed462e;
  padding: 24px;
}
.hero h1 {
  color: white;
  margin: 0;
  font-size: clamp(46px, 7vw, 76px);
}
.hero small {
  letter-spacing: 0.18em;
  color: #ff907e;
}
.switches,
.tiles {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 18px 0;
}
.tiles > * {
  flex: 1;
  min-width: 125px;
}
.switches button {
  border: 1px solid var(--rule);
  padding: 9px 12px;
  border-radius: 6px;
  font-weight: 650;
}
.switches [aria-pressed="true"] {
  background: #b73120;
  color: white;
}
.line {
  display: flex;
  gap: 12px;
  align-items: center;
  border-bottom: 1px solid var(--rule);
  padding: 14px 0;
  font-weight: 650;
}
.line span {
  flex: 1;
}
.line:hover {
  color: var(--accent);
}
strong {
  font: 700 28px var(--display);
  color: var(--accent);
}
small {
  display: block;
  font-weight: 450;
  opacity: 0.85;
}
p,
details,
.panel {
  margin: 12px 0;
}
input {
  width: 100%;
  padding: 12px;
  border: 1px solid var(--rule);
  border-radius: 5px;
  margin: 6px 0;
}
</style>
