<script setup>
import { ref, onMounted } from "vue";
import { fixtures } from "./editorial";
import { useSeason } from "./store";
const s = useSeason(),
  hosted = import.meta.env.VITE_CLOUD === "1",
  state = ref(null),
  error = ref(""),
  busy = ref(false);
async function load(path = "") {
  busy.value = true;
  error.value = "";
  try {
    const response = await fetch("/api/league" + path, {
      method: path ? "PUT" : "GET",
      headers: { "X-Roundbook": "1" },
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    state.value = result;
  } catch (e) {
    error.value = e.message;
  } finally {
    busy.value = false;
  }
}
onMounted(() => {
  if (hosted) load();
});
</script>
<template>
  <h2>Fan league</h2>
  <p>
    Free community picks · One point per correct main event. No prizes. Picks
    close at 00:00 UTC on the listed date. Only wins confirmed by the archive or
    the official event desk count.
  </p>
  <p v-if="!hosted">Community voting is available on the hosted site.</p>
  <RouterLink v-else-if="!s.user?.cloud" class="more" to="/account"
    >Sign in to join →</RouterLink
  >
  <p v-if="error" role="alert">{{ error }}</p>
  <div class="panel p-4 my-3" v-for="f in fixtures" :key="f.day">
    <small>{{ f.day }} · {{ f.city }}</small>
    <h3>{{ f.title }}</h3>
    <button
      v-for="id in f.ids"
      :key="id"
      class="cardline"
      :aria-pressed="state?.mine[f.day] === id"
      :disabled="
        busy || !state || !s.user?.cloud || state.closed.includes(f.day)
      "
      @click="load('/' + f.day + '/' + id)"
    >
      {{ state?.mine[f.day] === id ? "✓ " : ""
      }}{{ s.people[id]?.name || id }} ·
      {{ state?.votes[f.day + id] || 0 }} votes
    </button>
    <small v-if="state?.closed.includes(f.day)">Closed</small>
    <RouterLink
      class="more"
      :to="{ path: '/compare', query: { a: f.ids[0], b: f.ids[1] } }"
      >Head to head →</RouterLink
    >
  </div>
  <div v-if="state">
    <h2>Season standings</h2>
    <p>{{ state.players }} players · {{ state.scored }} results scored</p>
    <p v-if="s.user?.cloud">Your score · {{ state.points }} points</p>
    <p v-for="r in state.table" :key="r.score">
      {{ r.score }} points · {{ r.players }} players
    </p>
  </div>
</template>
