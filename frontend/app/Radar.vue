<script setup>
import { metrics } from "./fighter";
defineProps({ stats: Object });
function point(i, value) {
  const a = (i * Math.PI) / 3;
  return [110 + Math.sin(a) * 90 * value, 110 - Math.cos(a) * 90 * value];
}
function polygon(scale) {
  return metrics.map((m, i) => point(i, scale(i)).join(",")).join(" ");
}
</script>
<template>
  <div class="radar">
    <svg viewBox="0 0 220 220" aria-hidden="true">
      <polygon
        v-for="n in 4"
        :key="n"
        :points="polygon(() => n / 4)"
        stroke="#c2c4c6"
        fill="none"
      />
      <g v-for="([key], i) in metrics" :key="key">
        <line
          x1="110"
          y1="110"
          :x2="point(i, 1)[0]"
          :y2="point(i, 1)[1]"
          stroke="#c2c4c6"
        />
        <text
          text-anchor="middle"
          :x="point(i, 1.15)[0]"
          :y="point(i, 1.15)[1] + 4"
          font-size="11"
        >
          {{ i + 1 }}
        </text>
      </g>
      <polygon
        :points="
          polygon((i) =>
            Math.min(1, (stats[metrics[i][0]] ?? 0) / metrics[i][3]),
          )
        "
        stroke="#c7311b"
        stroke-width="2"
        fill="#f248273a"
      />
    </svg>
    <div>
      <div class="stat" v-for="([key, label, unit], i) in metrics" :key="key">
        <span>{{ i + 1 }}. {{ label }}</span
        ><b>{{ stats[key] == null ? "—" : stats[key] + unit }}</b>
      </div>
    </div>
  </div>
  <small
    >Significant strikes only. Axes 1 and 6 cap at 8 and 15 per minute. Others
    cap at 100%. Missing rates plot at the center.</small
  >
</template>
