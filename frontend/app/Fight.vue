<script setup>
import { ref, computed } from "vue";
import { useRoute } from "vue-router";
import { api, date, duration } from "./fighter";
const data = ref(),
  error = ref(""),
  round = ref(0),
  uid = useRoute().params.id;
const b = computed(() => data.value?.bout);
const lines = computed(() =>
  round.value ? data.value.rounds[round.value - 1] : b.value?.totals,
);
const labels = {
  sig: "Significant strikes",
  total: "Total strikes",
  kd: "Knockdowns",
  td: "Takedowns",
  sub: "Submission attempts",
  rev: "Reversals",
  control: "Control time",
  head: "Head",
  body: "Body",
  leg: "Leg",
  distance: "Distance",
  clinch: "Clinch",
  ground: "Ground",
};
function value(r, k) {
  if (k === "control") return duration(r[k]);
  return k + "Att" in r ? r[k] + " / " + r[k + "Att"] : r[k];
}
function bar(i, k) {
  const pair = lines.value;
  const sum = pair[0][k] + pair[1][k];
  return (sum ? (100 * pair[i][k]) / sum : 0) + "%";
}
async function load() {
  error.value = "";
  try {
    data.value = await api("history/fight/" + encodeURIComponent(uid));
    document.title = b.value.names.join(" vs ") + " · Roundbook";
  } catch (e) {
    error.value = e.message;
  }
}
load();
</script>
<template>
  <p v-if="error" role="alert">
    {{ error }} <button @click="load">Retry</button>
  </p>
  <div v-else-if="!b" role="status">Loading fight…</div>
  <template v-else>
    <RouterLink class="more" :to="'/history/events/' + b.eventId"
      >← {{ b.event }}</RouterLink
    >
    <section class="scoreboard">
      <div class="caption">{{ date(b.day) }} · {{ b.division }}</div>
      <h1>
        <RouterLink
          v-for="(n, i) in b.names"
          :key="n"
          :to="'/history/fighters/' + b.ids[i]"
          ><small>{{
            { W: "Win", L: "Loss", D: "Draw", NC: "No contest" }[b.outcomes[i]]
          }}</small
          ><Portrait :id="b.ids[i]" :size="112" />{{ n }}</RouterLink
        >
      </h1>
      <b>{{ b.method }} · R{{ b.round }} · {{ b.time }}</b>
      <small v-if="b.referee">Referee · {{ b.referee }}</small>
    </section>
    <div class="heading">
      <h2>Fight breakdown</h2>
      <small>Recorded results · Final</small>
      <RouterLink
        class="more"
        :to="{ path: '/compare', query: { a: b.ids[0], b: b.ids[1] } }"
        >Compare UFC records →</RouterLink
      >
    </div>
    <div class="panel" v-if="lines">
      <div class="tabs">
        <button
          v-for="i in data.rounds.length + 1"
          :key="i"
          @click="round = i - 1"
          :aria-pressed="round === i - 1"
        >
          {{ i === 1 ? "Total" : "Round " + (i - 1) }}
        </button>
      </div>
      <div class="duel">
        <strong><Portrait :id="b.ids[0]" :size="32" />{{ b.names[0] }}</strong
        ><small>Landed / attempted</small
        ><strong><Portrait :id="b.ids[1]" :size="32" />{{ b.names[1] }}</strong>
      </div>
      <div v-for="(label, k) in labels" :key="k" class="duel">
        <div>
          {{ value(lines[0], k) }}
          <div class="meter"><i :style="{ width: bar(0, k) }" /></div>
        </div>
        <span>{{ label }}</span>
        <div>
          {{ value(lines[1], k) }}
          <div class="meter"><i :style="{ width: bar(1, k) }" /></div>
        </div>
      </div>
      <small
        >Bars show each fighter’s share of the combined count or time. Strike
        locations and positions refer to significant strikes.</small
      >
    </div>
    <p v-else>Complete round statistics are unavailable for this fight.</p>
    <p class="panel mt-4" v-if="b.details">{{ b.details }}</p>
    <a class="more mt-4" :href="'http://ufcstats.com/fight-details/' + b.id"
      >View source on UFCStats ↗</a
    >
  </template>
</template>
