<script setup>
import { schedule, stories } from "./editorial";
import { date } from "./fighter";
import { useRoute } from "vue-router";
import { ArrowUpRight } from "@lucide/vue";
const route = useRoute();
const matchups = [
  ["yair-rodriguez", "steve-garcia"],
  ["sean-brady", "gabriel-bonfim"],
  ["joshua-van", "manel-kape"],
  ["quillan-salkilld", "benoit-saint-denis"],
  ["joe-pyfer", "bo-nickal"],
];
</script>
<template>
  <section v-if="route.name === 'News'">
    <h1>UFC news</h1>
    <p>Selected reporting from UFC.com · Updated 19 Dec 2026</p>
    <div class="panel">
      <a
        v-for="[title, desc, slug, tag] in stories"
        :key="slug"
        class="story"
        :href="'https://www.ufc.com/news/' + slug"
        ><span class="caption">{{ tag }}</span>
        <h3>{{ title }} <ArrowUpRight /></h3>
        {{ desc }}</a
      >
    </div>
    <a class="more mt-5" href="https://www.ufc.com/news"
      >Latest reporting on UFC.com ↗</a
    >
  </section>
  <section v-else>
    <h1>Fight schedule</h1>
    <p>
      Selected announced main events · Venue dates as of 19 Dec 2026. Matchups
      may change.
    </p>
    <div class="panel">
      <div
        class="fixture fixture-poster"
        v-for="([day, title, venue, city], index) in schedule"
        :key="day"
      >
        <b>{{ date(day) }}</b>
        <div>
          <h3>
            <template v-for="(id, i) in matchups[index]" :key="id"
              ><em v-if="i">vs</em
              ><RouterLink :to="'/history/fighters/' + id"
                ><Portrait :id="id" :size="48" />{{
                  title.split(" vs ")[i]
                }}</RouterLink
              ></template
            >
          </h3>
          <small>{{ venue }} · {{ city }}</small>
        </div>
        <RouterLink
          class="more"
          :to="{ path: '/history/events', query: { q: city.split(',')[0] } }"
          >Past events →</RouterLink
        >
      </div>
    </div>
    <a class="more mt-5" href="https://www.ufc.com/events"
      >Full schedule and start times on UFC.com ↗</a
    >
  </section>
</template>
