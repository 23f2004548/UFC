<script setup>
import MobileBar from "./MobileBar.vue";
import Utility from "./Utility.vue";
import { useSeason } from "./store";
import { useRoute } from "vue-router";
import { UserRound } from "@lucide/vue";
import { date } from "./fighter";
const s = useSeason(),
  route = useRoute();
s.session();
s.load();
const links = {
  Home: "/",
  Results: "/history/events",
  Schedule: "/schedule",
  Fighters: "/history/fighters",
  Rankings: "/rankings",
  Compare: "/compare",
  "Fight lab": "/lab",
  News: "/news",
};
</script>
<template>
  <header class="mast">
    <div class="wrap flex items-center justify-between flex-wrap">
      <RouterLink to="/" class="brand"><i></i>Roundbook</RouterLink>
      <nav aria-label="Main">
        <RouterLink
          v-for="(url, label) in links"
          :key="url"
          :class="{
            active: route.path === url || route.path.startsWith(url + '/'),
          }"
          :to="url"
          >{{ label }}</RouterLink
        >
      </nav>
      <RouterLink to="/account" class="account"
        ><UserRound :size="17" />{{ s.user?.username || "Sign in" }}</RouterLink
      >
    </div>
  </header>
  <Utility />
  <div v-if="s.events.length" class="ticker">
    <div class="wrap">
      <div class="ticker-label">UFC<br />RESULTS</div>
      <RouterLink
        v-for="e in s.events"
        :key="e.id"
        :to="'/fight/' + e.fights[0].id"
      >
        <small>{{ date(e.day) }} · FINAL</small>
        <div v-for="(n, i) in e.fights[0].names" :key="n">
          <b><Portrait :id="e.fights[0].ids[i]" :size="23" />{{ n }}</b
          ><span :class="e.fights[0].outcomes[i]">{{
            e.fights[0].outcomes[i]
          }}</span>
        </div>
      </RouterLink>
    </div>
  </div>
  <main class="wrap">
    <p v-if="s.notice" class="warning" role="alert">
      {{ s.notice }} <button @click="s.notice = ''">Dismiss</button>
    </p>
    <div v-if="s.loading" class="skeleton animate-pulse" role="status">
      Loading UFC records…
    </div>
    <div v-else-if="s.error" class="panel" role="alert">
      {{ s.error }} <button class="btn" @click="s.load">Retry</button>
    </div>
    <RouterView v-else :key="route.path" />
  </main>
  <footer class="wrap flex justify-between gap-4 flex-wrap">
    <span>Roundbook · Independent of UFC and ESPN</span>
    <a
      class="more"
      href="https://github.com/23f2004548/UFC/tree/main/backend/archive"
      >Data source and license ↗</a
    >
    <RouterLink to="/privacy" class="more">Privacy</RouterLink><RouterLink to="/credits" class="more">Image credits</RouterLink>
    <span v-if="s.coverage"
      >UFCStats records through {{ date(s.coverage.last) }} ·
      <a href="https://www.ufc.com/events">Official event updates ↗</a></span
    >
  </footer>
  <MobileBar/>
</template>
