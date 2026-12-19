<script setup>
import { ref, computed } from "vue";
import { useSeason } from "./store";
import { useRoute } from "vue-router";
import { api, date } from "./fighter";
import land from "./land.json";
const route = useRoute(),
  s = useSeason(),
  data = ref(null),
  error = ref(""),
  country = ref("USA"),
  q = ref(""),
  weight = ref(""),
  limit = ref(24),
  type = ref("");
api("history/explore")
  .then((d) => (data.value = d))
  .catch((e) => (error.value = e.message));
const coords = {
  USA: [-100, 39],
  Canada: [-106, 56],
  Brazil: [-51, -12],
  Argentina: [-63, -36],
  Chile: [-71, -30],
  Uruguay: [-56, -33],
  Mexico: [-102, 23],
  "Puerto Rico": [-66, 18],
  China: [104, 35],
  Japan: [139, 36],
  Philippines: [122, 12],
  Singapore: [104, 1],
  "South Korea": [127, 36],
  Australia: [134, -25],
  "New Zealand": [173, -41],
  Russia: [90, 60],
  Azerbaijan: [48, 40],
  Sweden: [16, 62],
  Germany: [10, 51],
  Netherlands: [5, 52],
  Ireland: [-8, 53],
  "United Kingdom": [-2, 55],
  Denmark: [10, 56],
  Poland: [20, 52],
  France: [2, 46],
  Croatia: [16, 45],
  Serbia: [21, 44],
  "Czech Republic": [15, 50],
  "United Arab Emirates": [54, 24],
  Qatar: [51, 25],
  "Saudi Arabia": [44, 23],
};
const matches = (id) =>
  s.people[id]?.name.toLowerCase().includes(q.value.trim().toLowerCase());
const filtered = computed(() =>
  data.value.events.filter((e) => !q.value || e.ids.some(matches)),
);
const counts = computed(() => {
  const c = {};
  for (const e of filtered.value) {
    const name = e.location.split(", ").at(-1);
    c[name] = (c[name] || 0) + 1;
  }
  return c;
});
const cards = computed(() =>
  filtered.value.filter(
    (e) => !country.value || e.location.split(", ").at(-1) === country.value,
  ),
);
const titles = computed(() =>
  data.value.titles.filter(
    (b) =>
      (!q.value || b.ids.some(matches)) &&
      (!weight.value || b.division === weight.value) &&
      (!type.value || (type.value === "Interim" ? b.interim : !b.interim)),
  ),
);
const reigns = [
  ["demetrious-johnson", 11, "Flyweight", "2013–17"],
  ["anderson-silva", 10, "Middleweight", "2007–12"],
  ["georges-st-pierre", 9, "Welterweight", "2008–13"],
  ["khabib-nurmagomedov", 3, "Lightweight", "2018–20"],
];
function select(n) {
  country.value = n;
  limit.value = 24;
}
</script>
<template>
  <p v-if="!data">{{ error || "Loading archive…" }}</p>
  <section v-else-if="route.path === '/map'">
    <h1>Fight atlas</h1>
    <p>
      Explore where fighters competed. Markers represent host countries and
      territories, not fighter nationalities.
    </p>
    <div class="controls">
      <label
        >Find a fighter<input
          v-model="q"
          @input="select('')"
          placeholder="Search by name"
          type="search" /></label
      ><label
        >Host<select v-model="country" @change="limit = 24">
          <option value="">All hosts</option>
          <option v-for="n in Object.keys(counts).sort()" :key="n" :value="n">
            {{ n }} ({{ counts[n] }})
          </option>
        </select></label
      >
    </div>
    <svg viewBox="0 0 720 320" class="atlas" aria-label="UFC event hosts">
      <path :d="land" fill="#354a5d" stroke="#728498" stroke-width=".4" />
      <g v-for="([x, y], name) in coords" :key="name">
        <circle
          v-if="counts[name]"
          :cx="(x + 180) * 2"
          :cy="(90 - y) * 2"
          :r="Math.min(12, 3 + Math.sqrt(counts[name]))"
          :fill="country === name ? '#ffd370' : '#ff563b'"
          stroke="white"
          stroke-width="1"
          @click="select(name)"
          style="cursor: pointer"
        >
          <title>{{ name }} · {{ counts[name] }}</title>
        </circle>
      </g></svg
    ><small>Map · Natural Earth</small>
    <h2>{{ country || "All hosts" }} · {{ cards.length }} events</h2>
    <div class="panel">
      <RouterLink
        class="cardline"
        v-for="e in cards.slice(0, limit)"
        :key="e.id"
        :to="'/history/events/' + e.id"
        ><strong>{{ e.name }}</strong
        ><span>{{ e.location }} · {{ e.day }}</span></RouterLink
      >
    </div>
    <button class="btn" v-if="limit < cards.length" @click="limit += 24">
      More events
    </button>
  </section>
  <section v-else>
    <h1>Championship history</h1>
    <h2>Selected title defense streaks</h2>
    <div class="breakdown panel detail">
      <RouterLink
        v-for="[id, count, division, years] in reigns"
        :key="id"
        :to="'/history/fighters/' + id"
        ><Portrait :id="id" :size="50" /><b>{{ s.people[id].name }}</b
        ><small>{{ division }} · {{ years }}</small>
        <h2>{{ count }} defenses</h2></RouterLink
      >
    </div>
    <a href="https://www.ufc.com/news/longest-ufc-title-reigns-legends-octagon"
      >UFC title reigns ↗</a
    >
    <h2>Title bouts · {{ titles.length }}</h2>
    <p>
      Standard divisions, including interim titles. Tournament and BMF fights
      excluded. Results alone cannot establish vacancies or title defenses.
    </p>
    <div class="controls">
      <input
        aria-label="Search title fighters"
        v-model="q"
        placeholder="Fighter name"
        type="search"
      /><select v-model="weight" aria-label="Weight class">
        <option value="">All divisions</option>
        <option
          v-for="d in [...new Set(data.titles.map((b) => b.division))].sort()"
          :key="d"
        >
          {{ d }}
        </option></select
      ><select v-model="type" aria-label="Belt">
        <option value="">All belts</option>
        <option>Interim</option>
        <option>Undisputed</option>
      </select>
    </div>
    <div class="panel">
      <RouterLink
        v-for="b in titles.slice(0, limit)"
        :key="b.id"
        class="cardline"
        :to="'/fight/' + b.id"
        ><span
          ><small
            >{{ date(b.day) }} · {{ b.interim ? "Interim " : ""
            }}{{ b.division }}</small
          ><b>{{ b.ids.map((id) => s.people[id].name).join(" vs ") }}</b></span
        ><span
          >{{
            b.outcomes.includes("W")
              ? s.people[b.ids[b.outcomes.indexOf("W")]].name
              : b.outcomes[0]
          }}
          · {{ b.method }}</span
        ></RouterLink
      >
    </div>
    <button v-if="limit < titles.length" @click="limit += 24" class="btn">
      More title fights
    </button>
  </section>
</template>
<style scoped>
.atlas {
  width: 100%;
  background: #101d2b;
  border-radius: 12px;
}
small {
  display: block;
  margin: 6px 0;
}
.cardline {
  gap: 12px;
  flex-wrap: wrap;
}
</style>
