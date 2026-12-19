<script setup>
import { computed, ref, watch } from "vue";
import { geoNaturalEarth1, geoPath } from "d3-geo";
import { feature } from "topojson-client";
import world from "world-atlas/countries-110m.json";
import countries from "./locations.json";
import { useSeason } from "./store";
const s = useSeason(),
  country = ref("Brazil"),
  q = ref(""),
  kind = ref("Events"),
  limit = ref(12);
const projection = geoNaturalEarth1().fitExtent(
  [
    [10, 10],
    [950, 470],
  ],
  { type: "Sphere" },
);
const land = geoPath(projection)(feature(world, world.objects.countries));
const groups = computed(() => {
  const g = {};
  for (const e of s.atlas.events) {
    const name = e.location.split(",").at(-1).trim();
    if (!g[name]) {
      const c = countries[name];
      g[name] = {
        name,
        events: [],
        ids: new Set(),
        xy: c && projection(c),
      };
    }
    g[name].events.push(e);
    e.fighters.forEach((id) => g[name].ids.add(id));
  }
  return Object.values(g).sort((a, b) => a.name.localeCompare(b.name));
});
const selected = computed(() =>
  groups.value.find((x) => x.name === country.value),
);
const matches = computed(() =>
  (kind.value === "Events"
    ? selected.value.events
    : [...selected.value.ids]
        .map((id) => s.people[id])
        .filter(Boolean)
        .sort((a, b) => a.name.localeCompare(b.name))
  ).filter((r) =>
    (r.name + " " + (r.location || ""))
      .toLowerCase()
      .includes(q.value.toLowerCase()),
  ),
);
watch([country, kind, q], () => (limit.value = 12));
</script>
<template>
  <h1>Fight atlas</h1>
  <p>
    Explore host countries and territories. Fighters are grouped by where they
    competed.
  </p>
  <div class="lab" v-if="selected">
    <svg
      viewBox="0 0 960 480"
      style="background: #101a26; border-radius: 10px; width: 100%"
      aria-label="Event venues by country"
    >
      <path :d="land" fill="#38485b" stroke="#172332" />
      <template v-for="g in groups" :key="g.name">
        <circle
          v-if="g.xy"
          :cx="g.xy[0]"
          :cy="g.xy[1]"
          :r="5 + Math.log2(g.events.length + 1)"
          :fill="country === g.name ? '#fff' : '#ff6041'"
          stroke="#351811"
          style="cursor: pointer"
          @click="country = g.name"
        >
          <title>{{ g.name }} · {{ g.events.length }} events</title>
        </circle>
      </template>
    </svg>
    <div class="grouped">
      <select v-model="country" aria-label="Host country">
        <option v-for="g in groups" :key="g.name">{{ g.name }}</option>
      </select>
      <button
        v-for="k in ['Events', 'Fighters']"
        :key="k"
        :class="{ btn: k === kind }"
        @click="kind = k"
      >
        {{ k === "Events" ? selected.events.length : selected.ids.size }}
        {{ k }}
      </button>
      <input
        type="search"
        v-model="q"
        :placeholder="'Filter ' + kind.toLowerCase()"
      />
    </div>
    <RouterLink
      class="record"
      v-for="r in matches.slice(0, limit)"
      :key="r.id"
      :to="'/history/' + kind.toLowerCase() + '/' + r.id"
      ><Portrait v-if="!r.location" :id="r.id" />{{ r.name }}
      <small v-if="r.location"
        >{{ r.location }} · {{ r.day }}</small
      ></RouterLink
    >
    <p v-if="!matches.length">No matches</p>
    <button v-if="matches.length > limit" class="btn" @click="limit += 24">
      Show more
    </button>
  </div>
  <p v-else>
    {{
      s.atlas.error ? "Archive unavailable. Reload to retry." : "Loading map…"
    }}
  </p>
</template>
