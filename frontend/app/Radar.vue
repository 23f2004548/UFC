<script setup>
import { ref, computed } from "vue";
import { rates } from "./fighter";
const props = defineProps({ pair: Array });
const selected = ref("Both");
const axes = Object.keys(rates);
function points(values) {
  return values
    .map((v, i) =>
      [
        150 + Math.round(Math.sin((i * Math.PI) / 2) * v),
        135 - Math.round(Math.cos((i * Math.PI) / 2) * v),
      ].join(","),
    )
    .join(" ");
}
const series = computed(() =>
  props.pair.map((f) => ({
    name: f.name,
    values: axes.map((k) => f.stats[k]),
  })),
);
</script>
<template>
  <section class="radar">
    <h2>Technique comparison</h2>
    <div class="tabs">
      <button
        v-for="name in ['Both', ...pair.map((f) => f.name)]"
        :key="name"
        @click="selected = name"
        :aria-pressed="selected === name"
      >
        {{ name }}
      </button>
    </div>
    <svg
      viewBox="0 0 300 270"
      role="img"
      aria-label="Percentage comparison from zero at center to 100 at edge. Exact values follow below."
    >
      <polygon
        v-for="v in [25, 50, 75, 100]"
        :key="v"
        :points="points(axes.map(() => v))"
        fill="none"
        stroke="#c5cbd3"
      />
      <path d="M150 35V235M50 135H250" stroke="#c5cbd3" />
      <template v-for="(f, i) in series" :key="f.name">
        <polygon
          v-if="
            (selected === 'Both' || selected === f.name) &&
            f.values.every(Number.isFinite)
          "
          :points="points(f.values)"
          :stroke="i ? '#135faa' : '#ce2233'"
          stroke-width="2.5"
          :stroke-dasharray="i ? '5 3' : null"
          :fill="i ? '#135faa29' : '#ce223329'"
        />
      </template>
      <g font-size="11" text-anchor="middle" fill="#243044">
        <text x="150" y="23">Strike accuracy</text>
        <text x="272" y="139">Defense</text>
        <text x="150" y="254">TD accuracy</text>
        <text x="25" y="139">TD def.</text>
      </g>
    </svg>
    <span
      v-for="(f, i) in series"
      :key="f.name"
      :style="{ color: i ? '#135faa' : '#ba1829' }"
      >{{ i ? "┄" : "━" }} {{ f.name }}
      {{
        f.values.every(Number.isFinite) ? "" : "· Incomplete data, omitted"
      }}</span
    >
    <small>0–100% · Each ring adds 25 percentage points</small>
  </section>
</template>
<style scoped>
.radar {
  text-align: center;
  padding: 15px;
}
.radar svg {
  max-width: 420px;
  display: block;
  margin: auto;
  width: 100%;
}
.tabs {
  justify-content: center;
  flex-wrap: wrap;
}
.radar span {
  display: inline-block;
  margin: 6px;
  font-weight: 700;
}
.radar small {
  display: block;
}
</style>
