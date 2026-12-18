<script setup>
import { ref, computed } from "vue";
import { useSeason } from "./store";
import { metrics } from "./fighter";
import Radar from "./Radar.vue";
const s = useSeason(),
  division = ref(s.divisions[0]),
  scope = ref("stats"),
  metric = ref("slpm");
const rows = computed(() =>
  s.rows
    .filter(
      (f) =>
        f.division === division.value && f[scope.value][metric.value] != null,
    )
    .sort(
      (a, b) => b[scope.value][metric.value] - a[scope.value][metric.value],
    ),
);
const unit = computed(() => metrics.find((m) => m[0] === metric.value)[2]);
</script>
<template>
  <h1>Analytics</h1>
  <div class="controls">
    <label
      >Division<select v-model="division">
        <option v-for="d in s.divisions" :key="d">{{ d }}</option>
      </select></label
    >
    <label
      >Scope<select v-model="scope">
        <option value="stats">Entire career</option>
        <option value="ufcStats">UFC only</option>
      </select></label
    >
    <label
      >Metric<select v-model="metric">
        <option v-for="[key, title] in metrics" :value="key" :key="key">
          {{ title }}
        </option>
      </select></label
    >
  </div>
  <div class="columns" v-if="rows.length">
    <section>
      <h2>Division comparison</h2>
      <div class="panel">
        <RouterLink
          class="bar"
          v-for="f in rows"
          :key="f.slug"
          :to="'/fighters/' + f.slug"
        >
          <div class="flex justify-between">
            <strong>{{ f.name }}</strong
            ><b>{{ f[scope][metric] }}{{ unit }}</b>
          </div>
          <div>
            <i
              :style="{
                width:
                  (100 * f[scope][metric]) / (rows[0][scope][metric] || 1) +
                  '%',
              }"
            ></i>
          </div>
        </RouterLink>
        <small
          >Bars scale to the highest value shown. Fighters without a recorded
          rate are excluded.</small
        >
      </div>
    </section>
    <section>
      <h2>{{ rows[0].name }}</h2>
      <div class="panel"><Radar :stats="rows[0][scope]" /></div>
    </section>
  </div>
  <p v-else>No recorded attempts for this metric.</p>
</template>
