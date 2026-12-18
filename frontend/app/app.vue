<script setup>
import { watchEffect } from "vue";
import { useRoute } from "vue-router";
import { UserRound, Radio } from "@lucide/vue";
import { useSeason } from "./store";
const store = useSeason(),
  route = useRoute();
let requested = false;
watchEffect(() => {
  if (route.name && route.name !== "History" && !requested) {
    requested = true;
    store.load();
  }
});
watchEffect(() => {
  if (route.name === "History") return;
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
          v-for="(path, name) in route.name === 'History'
            ? {
                Fighters: '/history/fighters',
                Events: '/history/events',
                'Demo season': '/demo',
              }
            : {
                History: '/history/fighters',
                Demo: '/demo',
                Rankings: '/rankings',
                Events: '/events',
                Analytics: '/analytics',
                Replay: '/replay',
              }"
          :key="path"
          :to="path"
          :class="{
            active:
              route.params.kind === name.toLowerCase() ||
              route.name === name ||
              (name === 'Demo' && route.name === 'Overview'),
          }"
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
    <div v-if="route.name === 'History'" class="wrap flex justify-between">
      <span>UFC results archive</span><span>Historical data</span>
    </div>
    <div v-else class="wrap flex justify-between">
      <span>Fictional data · Demo season</span><span>December 2026</span>
    </div>
  </div>
  <main class="wrap">
    <RouterView v-if="route.name === 'History'" :key="route.path" />
    <div v-else-if="store.loading" role="status" class="skeleton animate-pulse">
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
    ><span>Demo pages use fictional data. No affiliation with UFC.</span>
  </footer>
</template>
