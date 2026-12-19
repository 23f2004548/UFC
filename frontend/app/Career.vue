<script setup>
import { computed, ref } from "vue";
const props = defineProps({ fighter: Object });
const period = ref(0);
const streak = computed(() => {
  let run = 0,
    best = 0;
  for (const f of [...props.fighter.fights].reverse()) {
    run = f.outcomes[f.side] === "W" ? run + 1 : 0;
    best = Math.max(best, run);
  }
  return { run, best };
});
const fights = computed(() =>
  props.fighter.fights
    .slice(0, period.value || undefined)
    .filter((b) => b.performance),
);
function total(k) {
  return fights.value.reduce((n, b) => n + b.performance[k], 0);
}
function metric(k) {
  if (!fights.value.length) return "—";
  if (k === "control")
    return fights.value.some((b) => b.performance.control == null)
      ? "—"
      : Math.round(total(k) / fights.value.length) + "s avg";
  const att = total(k + "Att");
  return att
    ? total(k) + " / " + att + " · " + Math.round((total(k) * 100) / att) + "%"
    : "0 attempts";
}
</script>
<template>
  <section class="panel detail">
    <h2>Career timeline</h2>
    <p>
      Current win streak <b>{{ streak.run }}</b> · Longest
      <b>{{ streak.best }}</b> · Draws and no contests break a streak.
    </p>
    <div class="trail">
      <RouterLink
        v-for="b in [...fighter.fights].reverse()"
        :key="b.id"
        :to="'/fight/' + b.id"
        :title="b.day + ' · ' + b.names[1 - b.side]"
        :aria-label="
          b.day + ' ' + b.names[1 - b.side] + ' ' + b.outcomes[b.side]
        "
        ><span class="badge" :class="b.outcomes[b.side]">{{
          b.outcomes[b.side]
        }}</span
        ><small>{{ b.day.slice(0, 4) }}</small></RouterLink
      >
    </div>
    <div class="heading">
      <h2>Striking &amp; grappling</h2>
      <select aria-label="Analytics period" v-model.number="period">
        <option :value="0">All bouts</option>
        <option :value="5">Last five</option>
        <option :value="3">Last three</option>
      </select>
    </div>
    <small
      >{{ fights.length }} measured bouts · Landed / attempted · Average control
      per measured bout</small
    >
    <div class="breakdown">
      <div
        v-for="(label, k) in {
          head: 'Head',
          body: 'Body',
          leg: 'Legs',
          distance: 'Distance',
          clinch: 'Clinch',
          ground: 'Ground',
          td: 'Takedowns',
          control: 'Control',
        }"
        :key="k"
      >
        <small>{{ label }}</small
        ><b>{{ metric(k) }}</b>
      </div>
    </div>
    <p v-if="fights.length">
      {{ total("sub") }} submission attempts · {{ total("rev") }} reversals ·
      {{ total("kd") }} knockdowns
    </p>
  </section>
</template>
