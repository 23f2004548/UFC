<script setup>
import { useSeason } from "./store";
import { date, score, winner } from "./fighter";
import { schedule, stories, p4p } from "./editorial";
import { ArrowRight } from "@lucide/vue";
const s = useSeason(),
  latest = s.events[0],
  fight = latest.fights[0];
const winnerIndex = fight.outcomes.indexOf("W");
</script>
<template>
  <div class="sports">
    <div>
      <section class="bill">
        <svg viewBox="0 0 420 420" aria-hidden="true">
          <g transform="translate(210 210) rotate(22.5)">
            <polygon
              v-for="i in 27"
              :key="i"
              points="0,-190 134,-134 190,0 134,134 0,190 -134,134 -190,0 -134,-134"
              :transform="
                'scale(' + (0.32 + i * 0.038) + ') rotate(' + i * 1.3 + ')'
              "
            />
          </g>
        </svg>
        <div class="relative">
          <div class="kicker">
            <span class="tag">Final</span>{{ latest.name.split(":")[0] }} ·
            {{ date(latest.day) }}
          </div>
          <h1>
            {{ winner(fight) }}<br /><template v-if="winnerIndex >= 0"
              ><em>def.</em> {{ fight.names[1 - winnerIndex] }}</template
            >
          </h1>
          <p>
            {{ fight.method }} · Round {{ fight.round }} · {{ fight.time
            }}<br />{{ latest.location }}
          </p>
          <div class="flex gap-4 flex-wrap items-center">
            <RouterLink class="btn" :to="'/fight/' + fight.id"
              >Fight center <ArrowRight :size="16"
            /></RouterLink>
            <RouterLink :to="'/history/events/' + latest.id"
              >Full results →</RouterLink
            >
          </div>
        </div>
      </section>
      <div class="heading">
        <h2>Latest card</h2>
        <RouterLink class="more" to="/history/events">All results →</RouterLink>
      </div>
      <section class="panel">
        <RouterLink
          class="cardline"
          v-for="b in latest.fights.slice(0, 6)"
          :key="b.id"
          :to="'/fight/' + b.id"
        >
          <div>
            <strong>{{ b.names[0] }} <em>vs</em> {{ b.names[1] }}</strong
            ><small>{{ b.division }}</small>
          </div>
          <div>
            <b>{{ winner(b) }}</b
            ><small>{{ b.method }} · R{{ b.round }} {{ b.time }}</small>
          </div>
        </RouterLink>
      </section>
      <h2>Records desk</h2>
      <div class="tiles">
        <RouterLink
          v-for="[n, label, url] in [
            [s.coverage.events, 'Events', '/history/events'],
            [s.coverage.fighters, 'Fighters', '/history/fighters'],
            [s.coverage.bouts, 'Bouts', '/rankings'],
            [s.measured, 'With stats', '/compare'],
          ]"
          :key="label"
          class="panel"
          :to="url"
          ><small>{{ label }}</small>
          <h3>{{ n.toLocaleString("en-US") }}</h3></RouterLink
        >
      </div>
    </div>
    <aside>
      <section class="panel">
        <h2>Headlines</h2>
        <a
          class="story"
          v-for="[title, , slug, tag] in stories"
          :key="slug"
          :href="'https://www.ufc.com/news/' + slug"
          ><small>{{ tag }} · UFC.com ↗</small><strong>{{ title }}</strong></a
        >
      </section>
      <section class="panel">
        <h2>On deck</h2>
        <RouterLink
          class="story"
          v-for="[day, title, , city] in schedule.slice(0, 3)"
          :key="day"
          to="/schedule"
          ><small>{{ date(day) }} · {{ city }}</small
          ><strong>{{ title }}</strong></RouterLink
        >
        <RouterLink class="more" to="/schedule">Schedule →</RouterLink>
      </section>
      <section class="panel">
        <h2>Men’s pound-for-pound</h2>
        <small>UFC · December 2026</small>
        <RouterLink
          v-for="(id, i) in p4p.Men.slice(0, 5)"
          :key="id"
          class="cardline"
          :to="'/history/fighters/' + id"
          ><strong>{{ i + 1 }}. {{ s.people[id]?.name }}</strong
          >{{ score(s.people[id]) }}</RouterLink
        >
        <RouterLink class="more" to="/rankings">Full top 15 →</RouterLink>
      </section>
    </aside>
  </div>
</template>
