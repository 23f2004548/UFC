<script setup>
import { computed, ref } from "vue";
import { date } from "./fighter";
import rankings from "./rankings.json";
const props = defineProps({ fighter: Object });
const metrics = {
  sig: "Significant strikes landed",
  td: "Takedowns landed",
  kd: "Knockdowns",
};
const metric = ref("sig"),
  limit = ref(5);
const bouts = computed(() => props.fighter.fights.slice(0, limit.value));
const peak = computed(() =>
  Math.max(1, ...bouts.value.map((b) => b.performance?.[metric.value] ?? 0)),
);
const places = computed(() =>
  Object.entries(rankings.media.lists).flatMap(([title, rows]) => {
    const entry = rows.find((r) => r.id === props.fighter.id);
    return entry
      ? [title + " · " + (entry.rank === "C" ? "Champion" : "#" + entry.rank)]
      : [];
  }),
);
</script>
<template>
  <section class="panel trends">
    <RouterLink v-if="places.length" class="more" to="/rankings"
      >{{ places.join(" / ") }} · Media {{ rankings.media.updated }}</RouterLink
    >
    <h2>Fight trends</h2>
    <div class="controls">
      <label
        >Performance<select v-model="metric">
          <option v-for="(name, key) in metrics" :key="key" :value="key">
            {{ name }}
          </option>
        </select></label
      >
      <label
        >Period<select v-model="limit">
          <option :value="5">Last 5</option>
          <option :value="10">Last 10</option>
          <option :value="fighter.fights.length">All bouts</option>
        </select></label
      >
    </div>
    <RouterLink
      v-for="b in bouts"
      :key="b.id"
      class="trend"
      :to="'/fight/' + b.id"
      ><span
        >{{ b.names[1 - b.side] }}<small>{{ date(b.day) }}</small></span
      ><span class="track"
        ><i
          v-if="b.performance"
          :style="{ width: (b.performance[metric] / peak) * 100 + '%' }"
        ></i></span
      ><b>{{ b.performance?.[metric] ?? "—" }}</b></RouterLink
    >
    <small>Per bout · Newest first · — indicates missing stats</small>
  </section>
</template>
<style scoped>
.trends {
  margin: 18px 0;
  padding: 18px;
}
.trend {
  display: grid;
  grid-template-columns: minmax(105px, 1fr) 2fr 34px;
  align-items: center;
  gap: 10px;
  padding: 9px 0;
  border-bottom: 1px solid #ddd;
  font-size: 14px;
}
small {
  display: block;
  margin-top: 4px;
}
.track {
  background: #edf0f4;
  height: 10px;
}
.track i {
  display: block;
  background: #cc2434;
  height: 100%;
}
.trend b {
  text-align: right;
}
select {
  max-width: 100%;
}
</style>
