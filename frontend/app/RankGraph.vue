<script setup>
import { ref, computed, watch, onMounted } from "vue";
const data = ref({}),
  name = ref("Jon Jones"),
  division = ref("Light Heavyweight"),
  index = ref(0),
  error = ref(false);
const divisions = computed(() => Object.keys(data.value[name.value] || {}));
const points = computed(() =>
  Object.entries(data.value[name.value]?.[division.value] || {})
    .sort()
    .map(([d, r]) => [d, r, Date.parse(d)]),
);
const x = (p) =>
  24 +
  (748 * (p[2] - points.value[0][2])) /
    (points.value.at(-1)[2] - points.value[0][2] || 1);
const y = (p) => 18 + p[1] * 11;
const point = computed(() => points.value[index.value]);
watch(name, () => (division.value = divisions.value[0]), { flush: "sync" });
watch(points, (p) => (index.value = p.length - 1));
onMounted(async () => {
  try {
    data.value = await (await fetch("/rank-history.json")).json();
  } catch {
    error.value = true;
  }
});
function pick(e) {
  const box = e.currentTarget.getBoundingClientRect(),
    pos = ((e.clientX - box.left) / box.width) * 800;
  index.value = points.value.reduce(
    (a, p, i) =>
      Math.abs(x(p) - pos) < Math.abs(x(points.value[a]) - pos) ? i : a,
    0,
  );
}
</script>
<template>
  <section class="lab">
    <h2>Ranking history</h2>
    <div class="grouped">
      <select v-model="name" aria-label="Ranked fighter">
        <option v-for="n in Object.keys(data).sort()" :key="n">
          {{ n }}
        </option></select
      ><select aria-label="Ranking division" v-model="division">
        <option v-for="d in divisions" :key="d">{{ d }}</option>
      </select>
    </div>
    <template v-if="point">
      <b>{{ point[0] }} · {{ point[1] ? "#" + point[1] : "Champion" }}</b>
      <svg
        viewBox="0 0 800 220"
        style="width: 100%; cursor: crosshair"
        @pointermove="pick"
        @click="pick"
      >
        <g v-for="n in [0, 5, 10, 15]" :key="n">
          <text x="0" :y="23 + n * 11" fill="currentColor" font-size="14">
            {{ n || "C" }}
          </text>
          <path :d="'M24 ' + (18 + n * 11) + 'H780'" stroke="var(--rule)" />
        </g>
        <path
          v-for="(p, i) in points.slice(1)"
          :key="p[0]"
          :d="'M' + x(points[i]) + ' ' + y(points[i]) + 'H' + x(p) + 'V' + y(p)"
          stroke="var(--accent)"
          stroke-width="3"
          fill="none"
          :stroke-dasharray="p[2] - points[i][2] > 35 * 86400000 ? '4 6' : null"
        />
        <circle :cx="x(point)" :cy="y(point)" r="7" fill="currentColor" />
      </svg>
      <input
        type="range"
        min="0"
        :max="points.length - 1"
        v-model.number="index"
        aria-label="Ranking date"
      />
      <small
        >{{ points[0][0] }} — {{ points.at(-1)[0] }} ·
        {{ points.length }} published entries. Dashed lines span gaps over 35
        days.
        <a
          href="https://www.kaggle.com/datasets/jerzyszocik/ufc-rankings-history"
          >Ranking archive ↗</a
        ></small
      >
    </template>
    <p v-else>{{ error ? "Rankings unavailable." : "Loading rankings…" }}</p>
  </section>
</template>
