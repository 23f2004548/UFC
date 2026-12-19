<script setup>
import rankings from "./rankings.json";
const topMen = rankings.media.lists["Men's Pound-for-Pound"].slice(0, 5);
import { useSeason } from "./store";
import { date, score, winner } from "./fighter";
import { fixtures, stories } from "./editorial";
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
        <div class="relative">
          <div class="kicker">
            <span class="tag">Final</span>{{ latest.name.split(":")[0] }} ·
            {{ date(latest.day) }}
          </div>
          <h1>
            <Portrait
              v-if="winnerIndex >= 0"
              :id="fight.ids[winnerIndex]"
              :size="66"
            />{{ winner(fight) }}<br /><template v-if="winnerIndex >= 0"
              ><em>def.</em>
              <Portrait :id="fight.ids[1 - winnerIndex]" :size="56" />{{
                fight.names[1 - winnerIndex]
              }}</template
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
            <strong class="matchnames"
              ><span><Portrait :id="b.ids[0]" />{{ b.names[0] }}</span>
              <em>vs</em>
              <span><Portrait :id="b.ids[1]" />{{ b.names[1] }}</span></strong
            ><small>{{ b.division }}</small>
          </div>
          <div>
            <b>{{ winner(b) }}</b><small
              >{{ b.method }} · R{{ b.round }} {{ b.time }}</small
            >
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
          v-for="{ day, title, city } in fixtures
            .filter((f) => f.start > Date.now())
            .slice(0, 3)"
          :key="day"
          to="/schedule"
          ><small>{{ date(day) }} · {{ city }}</small
          ><strong>{{ title }}</strong></RouterLink
        >
        <RouterLink class="more" to="/schedule">Schedule →</RouterLink>
      </section>
      <section class="panel">
        <h2>Men’s pound-for-pound</h2>
        <small>UFC media · {{ rankings.media.updated }}</small>
        <RouterLink
          v-for="{ id, rank } in topMen"
          :key="id"
          class="cardline"
          :to="'/history/fighters/' + id"
          ><strong
            >{{ rank }}. <Portrait :id="id" :size="32" />{{
              s.people[id]?.name
            }}</strong
          >{{ score(s.people[id]) }}</RouterLink
        >
        <RouterLink class="more" to="/rankings">Full top 15 →</RouterLink>
      </section>
    </aside>
  </div>
</template>
