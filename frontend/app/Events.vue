<script setup>
import { useRoute } from "vue-router";
import { ArrowRight } from "@lucide/vue";
import { date } from "./fighter";
import { useSeason } from "./store";
const s = useSeason(),
  slug = useRoute().params.slug;
const card = s.events.find((e) => e.slug === slug);
</script>
<template>
  <template v-if="!slug">
    <h1>Events</h1>
    <section
      v-for="(group, title) in {
        'Upcoming cards': s.upcoming,
        'Completed events': s.finished,
      }"
      :key="title"
    >
      <h2>{{ title }}</h2>
      <div class="grid gap-4 md:grid-cols-2">
        <RouterLink
          v-for="e in group"
          :key="e.slug"
          class="panel event"
          :to="'/events/' + e.slug"
        >
          <div class="caption">{{ date(e.day) }} · {{ e.city }}</div>
          <h3>{{ e.title }} <ArrowRight :size="20" /></h3>
          <p v-if="e.fights.length">
            {{ s.people[e.fights[0].red].name }} vs
            {{ s.people[e.fights[0].blue].name }} · {{ e.fights.length }} bouts
          </p>
        </RouterLink>
      </div>
    </section>
  </template>
  <template v-else-if="card">
    <RouterLink class="more" to="/events">← All events</RouterLink>
    <h1>{{ card.title }}</h1>
    <p>
      {{ date(card.day) }} · {{ card.city }} ·
      {{ card.upcoming ? "Upcoming card" : "Results" }}
    </p>
    <div class="panel">
      <div v-for="(fight, i) in card.fights" :key="fight.slug" class="bout">
        <div class="caption">
          {{ i === 0 ? "Main event · " : "" }}{{ s.people[fight.red].division }}
        </div>
        <div class="match">
          <RouterLink :to="'/fighters/' + fight.red">{{
            s.people[fight.red].name
          }}</RouterLink>
          <em>vs</em>
          <RouterLink :to="'/fighters/' + fight.blue">{{
            s.people[fight.blue].name
          }}</RouterLink>
        </div>
        <small>{{
          fight[fight.result]
            ? s.people[fight[fight.result]].name + " wins · " + fight.method
            : fight.result.toUpperCase()
        }}</small>
      </div>
    </div>
  </template>
  <h1 v-else>Event not found</h1>
</template>
