<script setup>
import { geoNaturalEarth1, geoPath } from "d3-geo";
import { feature } from "topojson-client";
import world from "world-atlas/countries-110m.json";
import { ref } from "vue";
import { useSeason } from "./store";
const s = useSeason();
const project = geoNaturalEarth1().fitExtent(
  [
    [15, 15],
    [935, 465],
  ],
  { type: "Sphere" },
);
const land = geoPath(project)(feature(world, world.objects.countries));
const gyms = [
  [
    "USA",
    "American Top Team",
    "Coconut Creek",
    [-80.18, 26.25],
    ["dustin-poirier"],
    "athlete/dustin-poirier",
  ],
  [
    "Australia",
    "Freestyle Fighting Gym",
    "Wollongong",
    [150.89, -34.43],
    ["alexander-volkanovski"],
    "athlete/alexander-volkanovski",
  ],
  [
    "New Zealand",
    "City Kickboxing",
    "Auckland",
    [174.76, -36.85],
    ["dan-hooker", "kai-kara-france"],
    "news/city-kickboxing-global-mma-powerhouse",
  ],
];
const active = ref(0);
</script>
<template>
  <h2>Training camps</h2>
  <p>
    Selected nationalities and documented gym affiliations. City markers are
    approximate. Camps can change.
  </p>
  <svg
    viewBox="0 0 950 480"
    role="img"
    aria-label="Training camp locations in the United States, Australia and New Zealand"
  >
    <path :d="land" fill="#8797ab" opacity=".45" />
    <circle
      v-for="(g, i) in gyms"
      :key="g[1]"
      :cx="project(g[3])[0]"
      :cy="project(g[3])[1]"
      :r="active === i ? 14 : 9"
      fill="#df4327"
      stroke="white"
      stroke-width="3"
      @click="active = i"
      style="cursor: pointer"
    />
  </svg>
  <button
    class="cardline"
    v-for="(g, i) in gyms"
    :key="g[0]"
    @click="active = i"
    :aria-pressed="active === i"
  >
    {{ active === i ? "●" : "○" }} {{ g[0] }} · {{ g[1] }}
  </button>
  <div class="panel p-4">
    <h2>{{ gyms[active][2] }}</h2>
    <RouterLink
      class="cardline"
      v-for="id in gyms[active][4]"
      :key="id"
      :to="'/fighters/' + id"
      ><Portrait :id="id" />{{ s.people[id]?.name }}</RouterLink
    >
    <a class="more" :href="'https://www.ufc.com/' + gyms[active][5]"
      >UFC source ↗</a
    >
  </div>
</template>
