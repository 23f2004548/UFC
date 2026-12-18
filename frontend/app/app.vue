<script setup>
import { watchEffect } from "vue";
import { useRoute } from "vue-router";
import { UserRound, Radio } from "@lucide/vue";
import { useSeason } from "./store";
const store = useSeason(),
  route = useRoute();
store.load();
watchEffect(() => {
  const slug = route.params.slug;
  const title =
    store.people[slug]?.name ||
    store.events.find((e) => e.slug === slug)?.title ||
    route.name;
  document.title = title + " · Roundbook";
  document.querySelector("meta[name=description]").content =
    title +
    " | Fictional MMA records, fight cards and round statistics from Roundbook.";
});
</script>

<template>
  <header class="mast">
    <div class="wrap flex items-center justify-between flex-wrap">
      <RouterLink to="/" class="brand"><i></i>Roundbook</RouterLink>
      <nav>
        <RouterLink
          v-for="(path, name) in {
            Overview: '/',
            Rankings: '/rankings',
            Events: '/events',
            Analytics: '/analytics',
            Replay: '/replay',
          }"
          :key="path"
          :to="path"
          :class="{ active: route.name === name }"
          ><Radio v-if="name === 'Replay'" :size="15" />{{ name }}</RouterLink
        >
      </nav>
      <RouterLink class="account" to="/account"
        ><UserRound :size="16" />{{
          store.user?.username || "Sign in"
        }}</RouterLink
      >
    </div>
  </header>
  <div class="strip">
    <div class="wrap flex justify-between">
      <span>Fictional data · Demo season</span><span>December 2026</span>
    </div>
  </div>
  <main class="wrap">
    <div v-if="store.loading" role="status" class="skeleton animate-pulse">
      Loading season…
    </div>
    <div class="panel" v-else-if="store.error" role="alert">
      {{ store.error }}
      <button class="btn" @click="store.load">Try again</button>
    </div>
    <template v-else>
      <p v-if="store.notice" role="alert" class="warning">
        {{ store.notice }} <button @click="store.notice = ''">Dismiss</button>
      </p>
      <RouterView :key="route.fullPath" />
    </template>
  </main>
  <footer class="wrap flex justify-between gap-4 flex-wrap">
    <span>Roundbook · Independent MMA learning project</span
    ><span>Simulated records and replays. No affiliation with UFC.</span>
  </footer>
</template>
