<script setup>
import { computed, ref } from "vue";
import { duration } from "./fighter";
const props = defineProps({ fighter: Object });
const fights = computed(() => [...props.fighter.fights].reverse());
const selected = ref(fights.value.length - 1);
const fight = computed(() => fights.value[selected.value]);
const streaks = computed(() => {
  let current = 0,
    best = 0;
  for (const b of fights.value) {
    current = b.outcomes[b.side] === "W" ? current + 1 : 0;
    best = Math.max(best, current);
  }
  return { current, best };
});
const stats = computed(() => props.fighter.stats);
</script>
<template>
  <section class="lab">
    <h2>Career timeline</h2>
    <div class="grouped">
      <b>{{ streaks.current }} straight wins</b> · Career best
      {{ streaks.best }} <small>UFC bouts only. Any non-win ends a run.</small>
    </div>
    <div class="grouped">
      <button
        v-for="(b, i) in fights"
        :key="b.id"
        class="resultDot"
        :data-result="b.outcomes[b.side]"
        :aria-pressed="i === selected"
        :title="b.day + ' vs ' + b.names[1 - b.side]"
        @click="selected = i"
      >
        {{ b.outcomes[b.side] }}
      </button>
    </div>
    <RouterLink class="record" :to="'/fight/' + fight.id"
      >{{ fight.day }} · vs {{ fight.names[1 - fight.side] }} ·
      {{ fight.method }} · R{{ fight.round }} ↗</RouterLink
    >
    <template v-if="fighter.measured"
      ><h3>Striking &amp; grappling</h3>
      <small>Landed / attempted · {{ fighter.measured }} measured bouts</small>
      <div
        class="metricRow"
        v-for="k in [
          'head',
          'body',
          'leg',
          'distance',
          'clinch',
          'ground',
          'td',
        ]"
        :key="k"
      >
        <span>{{ k === "td" ? "Takedowns" : k }}</span
        ><progress :value="stats[k]" :max="stats[k + 'Att'] || 1" /><b
          >{{ stats[k] }} / {{ stats[k + "Att"] }}</b
        >
      </div>
      <div class="grouped">
        Control {{ duration(stats.control) }} · {{ stats.sub }} submission
        attempts · {{ stats.rev }} reversals
      </div></template
    >
  </section>
</template>
<style scoped>
.resultDot {
  border-radius: 5px;
  background: #59677b;
  color: white;
  font-weight: bold;
  width: 32px;
  height: 34px;
}
.resultDot[data-result="W"] {
  background: #11765e;
}
.resultDot[data-result="L"] {
  background: #b73d30;
}
.resultDot[aria-pressed="true"] {
  outline: 2px solid currentColor;
  outline-offset: 2px;
  box-shadow: 0 0 0 4px #8193aa;
}
.metricRow {
  display: grid;
  grid-template-columns: 85px 1fr 98px;
  gap: 8px;
  text-transform: capitalize;
  font-size: 13px;
  margin: 10px 0;
  align-items: center;
}
.metricRow progress {
  width: 100%;
  height: 10px;
  accent-color: var(--accent);
}
.metricRow b {
  text-align: right;
}
</style>
