<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { Bookmark } from "@lucide/vue";
import { useSeason } from "./store";
import { api, date, record } from "./fighter";
import Radar from "./Radar.vue";
const s = useSeason(),
  slug = useRoute().params.slug,
  router = useRouter();
const f = ref(null),
  scope = ref("career"),
  error = ref("");
const stats = computed(() =>
  scope.value === "ufc" ? f.value.ufcStats : f.value.stats,
);
const history = computed(() =>
  f.value.history.filter(
    (h) => scope.value === "career" || h.promotion === "UFC",
  ),
);
async function load() {
  error.value = "";
  try {
    f.value = (await api("fighters/" + encodeURIComponent(slug))).fighter;
  } catch (e) {
    error.value = e.message;
  }
}
onMounted(load);
</script>
<template>
  <div v-if="error" class="panel" role="alert">
    {{ error }} <button @click="load" class="btn">Retry</button>
  </div>
  <div v-else-if="!f" class="skeleton animate-pulse">Loading profile…</div>
  <template v-else>
    <RouterLink class="more" to="/rankings">← Rankings</RouterLink>
    <div class="heading">
      <div>
        <h1>{{ f.name }}</h1>
        <p>
          <span v-if="f.nickname">“{{ f.nickname }}” · </span>{{ f.country }} ·
          {{ f.stance }} · {{ f.division }}
        </p>
      </div>
      <button
        class="btn dark"
        :aria-pressed="s.saved(slug)"
        @click="s.user ? s.toggle(slug) : router.push('/account')"
      >
        <Bookmark :size="17" />{{ s.saved(slug) ? "Saved" : "Save fighter" }}
      </button>
    </div>
    <div class="tabs">
      <button
        v-for="(label, key) in { career: 'Entire career', ufc: 'UFC only' }"
        :key="key"
        :aria-pressed="scope === key"
        @click="scope = key"
      >
        {{ label }}
      </button>
    </div>
    <div class="tiles">
      <div
        v-for="(value, label) in {
          'W–L–D': record(f[scope]),
          Streak: f[scope].streak,
          'Strikes landed': stats.landed,
          Takedowns: stats.takedowns,
        }"
        :key="label"
      >
        <small>{{ label }}</small>
        <h2>{{ value }}</h2>
      </div>
    </div>
    <div class="columns">
      <section>
        <h2>Performance</h2>
        <div class="panel"><Radar :stats="stats" /></div>
      </section>
      <section>
        <h2>Division rank</h2>
        <div class="panel">
          <div class="stat" v-for="r in f.ranking" :key="r.day">
            {{ date(r.day) }} <b>#{{ r.position }}</b>
          </div>
          <p v-if="!f.ranking.length">Unranked</p>
          <h3>Striking</h3>
          <p>
            {{ stats.landed }} of {{ stats.attempted }} significant strikes
            landed. {{ stats.absorbed ?? "—" }} absorbed per minute.
          </p>
          <RouterLink class="more" to="/analytics"
            >Explore division analytics →</RouterLink
          >
        </div>
      </section>
    </div>
    <h2>Fight history</h2>
    <div class="panel">
      <p v-if="!history.length">No completed fights in this view.</p>
      <details v-for="h in history" :key="h.event + h.opponent">
        <summary>
          <b class="outcome" :class="{ loss: h.outcome === 'L' }">{{
            h.outcome
          }}</b>
          {{ s.people[h.opponent].name }} · {{ h.method }}
          <small>{{ date(h.day) }} · {{ h.promotion }}</small>
        </summary>
        <div class="flex justify-between flex-wrap gap-2">
          <RouterLink class="more" :to="'/events/' + h.event"
            >View event</RouterLink
          ><RouterLink class="more" :to="'/fighters/' + h.opponent"
            >Opponent profile</RouterLink
          >
        </div>
        <table>
          <caption>
            Round totals · landed / attempted
          </caption>
          <thead>
            <tr>
              <th>Round</th>
              <th>Strikes</th>
              <th>Absorbed</th>
              <th>TD</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in h.rounds" :key="r.number">
              <td>{{ r.number }}</td>
              <td>{{ r.landed }} / {{ r.attempted }}</td>
              <td>{{ r.absorbed }}</td>
              <td>{{ r.takedowns }} / {{ r.shots }}</td>
            </tr>
          </tbody>
        </table>
      </details>
    </div>
  </template>
</template>
