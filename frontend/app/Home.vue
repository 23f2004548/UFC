<script setup>
import { ref, computed } from "vue";
import { ArrowRight, MapPin, CalendarDays, Radio } from "@lucide/vue";
import { useSeason } from "./store";
import { date } from "./fighter";
import FighterRow from "./FighterRow.vue";
const s = useSeason(),
  division = ref(s.divisions[0]);
const next = s.upcoming[0],
  latest = s.finished[0];
const head = next?.fights[0];
const leaders = computed(() =>
  s.rows.filter((f) => f.division === division.value && f.rank).slice(0, 5),
);
</script>
<template>
  <section class="hero" v-if="head">
    <svg viewBox="0 0 500 420" class="ring" aria-hidden="true">
      <g transform="translate(250 210) rotate(15)">
        <polygon
          v-for="i in 26"
          :key="i"
          points="-90,-220 90,-220 220,-90 220,90 90,220 -90,220 -220,90 -220,-90"
          :transform="
            'scale(' + (0.24 + i * 0.043) + ') rotate(' + i * 1.5 + ')'
          "
        />
      </g>
    </svg>
    <div class="relative">
      <div class="kicker">
        <span class="tag">Up next</span> {{ next.title }}
      </div>
      <h1>
        {{ s.people[head.red].name }} <em>vs</em> {{ s.people[head.blue].name }}
      </h1>
      <div class="meta">
        <CalendarDays :size="17" />{{ date(next.day) }} <MapPin :size="17" />{{
          next.city
        }}
        · {{ s.people[head.red].division }}
      </div>
      <RouterLink class="btn" :to="'/events/' + next.slug"
        >View fight card <ArrowRight :size="17"
      /></RouterLink>
    </div>
  </section>
  <div class="columns">
    <section>
      <div class="heading">
        <h2>Division leaders</h2>
        <RouterLink class="more" to="/rankings"
          >All rankings <ArrowRight :size="16"
        /></RouterLink>
      </div>
      <div class="panel">
        <div class="tabs">
          <button
            v-for="d in s.divisions"
            :key="d"
            :aria-pressed="division === d"
            @click="division = d"
          >
            {{ d }}
          </button>
        </div>
        <FighterRow v-for="f in leaders" :key="f.slug" :fighter="f" compact />
      </div>
    </section>
    <section v-if="latest">
      <div class="heading">
        <h2>Latest results</h2>
        <RouterLink class="more" to="/events"
          >All events <ArrowRight :size="16"
        /></RouterLink>
      </div>
      <div class="panel">
        <RouterLink :to="'/events/' + latest.slug" class="block"
          ><div class="caption">{{ date(latest.day) }} · {{ latest.city }}</div>
          <h3>{{ latest.title }}</h3>
          <div
            class="result"
            v-for="fight in latest.fights.slice(0, 3)"
            :key="fight.slug"
          >
            <strong
              >{{ s.people[fight.red].name }} <em>vs</em>
              {{ s.people[fight.blue].name }}</strong
            >
            <small
              >{{
                fight[fight.result]
                  ? s.people[fight[fight.result]].name + " wins"
                  : fight.result.toUpperCase()
              }}
              · {{ fight.method }}</small
            >
          </div>
        </RouterLink>
        <RouterLink class="btn dark w-full" to="/replay"
          ><Radio :size="17" /> Watch simulated replay</RouterLink
        >
      </div>
    </section>
  </div>
</template>
