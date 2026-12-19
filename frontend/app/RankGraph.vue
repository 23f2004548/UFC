<script setup>
import { computed, ref, watch } from "vue";
import weekly from "./weekly.json";
const props = defineProps({ id: String });
const series = computed(() => weekly.series[props.id] || {});
const group = ref(""),
  cursor = ref(0);
watch(series, (v) => (group.value = Object.keys(v)[0]), { immediate: true });
const dots = computed(() =>
  (series.value[group.value] || []).flatMap(([from, to, rank]) =>
    Array.from({ length: to - from + 1 }, (_, i) => ({
      i: from + i,
      rank,
      day: weekly.dates[from + i],
    })),
  ),
);
watch(dots, (ds) => (cursor.value = ds.length - 1), { immediate: true });
const point = computed(() => dots.value[cursor.value]);
const x = (d) =>
  35 +
  (510 * (Date.parse(d.day) - Date.parse(dots.value[0].day))) /
    Math.max(
      1,
      Date.parse(dots.value.at(-1).day) - Date.parse(dots.value[0].day),
    );
const path = computed(() =>
  dots.value
    .map(
      (d, i) =>
        (dots.value[i - 1]?.i === d.i - 1 ? "L" : "M") +
        x(d) +
        " " +
        (10 + d.rank * 9),
    )
    .join(" "),
);
</script>
<template>
  <section v-if="point" class="panel detail">
    <h2>Ranking history</h2>
    <div class="controls">
      <label
        >Ranking category<select v-model="group">
          <option v-for="(_, g) in series" :key="g">{{ g }}</option>
        </select></label
      >
      <b>{{ point.day }} · {{ point.rank ? "#" + point.rank : "Champion" }}</b>
    </div>
    <svg
      viewBox="0 0 560 156"
      role="img"
      aria-label="Historical ranks, higher is better. Use the slider for exact dates."
    >
      <g v-for="v in [0, 5, 10, 15]" :key="v">
        <text x="2" :y="15 + v * 9" fill="currentColor" font-size="14">
          {{ v || "C" }}
        </text>
        <path
          :d="'M32 ' + (10 + v * 9) + 'H550'"
          stroke="currentColor"
          opacity=".15"
        />
      </g>
      <path :d="path" fill="none" stroke="#e64c31" stroke-width="3" />
      <circle
        v-for="d in dots"
        :key="d.i"
        :cx="x(d)"
        :cy="10 + d.rank * 9"
        r="2"
        fill="#e64c31"
      />
      <circle
        :cx="x(point)"
        :cy="10 + point.rank * 9"
        r="6"
        fill="currentColor"
      />
    </svg>
    <input
      aria-label="Published ranking date"
      type="range"
      min="0"
      :max="dots.length - 1"
      v-model.number="cursor"
      :aria-valuetext="point.day"
      style="width: 100%; accent-color: #df4227"
    />
    <div class="flex justify-between">
      <small>{{ dots[0].day }}</small
      ><small>{{ dots.at(-1).day }}</small>
    </div>
    <small
      >Published appearances only ·
      <a
        href="https://github.com/rfordatascience/tidytuesday/tree/main/data/2026/2026-07-07"
        >TidyTuesday / fightr ↗</a
      >
      · Archive ends June 16, 2026</small
    >
  </section>
</template>
