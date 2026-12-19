<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { useSeason } from "./store";
import { useRoute, useRouter } from "vue-router";
import { Search, Sun, Moon, Download } from "@lucide/vue";
import { api } from "./fighter";
const s = useSeason(),
  route = useRoute(),
  router = useRouter(),
  term = ref(""),
  active = ref(0),
  field = ref(),
  open = ref(false),
  install = ref(null);
const dark = ref(false);
try {
  dark.value = localStorage.roundbookTheme === "dark";
} catch {}
watch(
  dark,
  (v) => {
    document.documentElement.classList.toggle("night", v);
    try {
      localStorage.roundbookTheme = v ? "dark" : "light";
    } catch {}
  },
  { immediate: true },
);
const norm = (v) =>
  v
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
const results = computed(() => {
  const q = norm(term.value);
  if (!q) return [];
  return [
    ["fighters", s.roster],
    ["events", s.atlas.events],
  ].flatMap(([kind, list]) =>
    list
      .filter((x) => norm(x.name + " " + (x.location || "")).includes(q))
      .slice(0, kind === "events" ? 4 : 6)
      .map((x) => ({ ...x, path: "/history/" + kind + "/" + x.id })),
  );
});
function close() {
  open.value = false;
  term.value = "";
}
watch(() => route.fullPath, close);
watch(term, () => (active.value = 0));
function move(n) {
  active.value =
    (active.value + n + results.value.length) %
    Math.max(1, results.value.length);
}
function go() {
  if (results.value[active.value])
    router.push(results.value[active.value].path);
  close();
}
function shortcut(e) {
  if (e.key === "/" && !e.target.closest("input,textarea,select")) {
    e.preventDefault();
    field.value.focus();
  }
}
function capture(e) {
  e.preventDefault();
  install.value = e;
}
onMounted(() => {
  window.addEventListener("keydown", shortcut);
  window.addEventListener("beforeinstallprompt", capture);
  if (
    import.meta.env.PROD &&
    import.meta.env.VITE_ANDROID !== "1" &&
    "serviceWorker" in navigator
  )
    navigator.serviceWorker.register("/sw.js");
  api("history/atlas")
    .then((v) => (s.atlas = v))
    .catch(() => (s.atlas.error = true));
  api("editorial")
    .then((v) => (s.edits = v.edits))
    .catch(() => (s.notice = "Editorial corrections could not load."));
});
onUnmounted(() => {
  window.removeEventListener("keydown", shortcut);
  window.removeEventListener("beforeinstallprompt", capture);
});
</script>
<template>
  <div class="utility">
    <div class="wrap">
      <div
        class="finder"
        @focusout="
          !$event.currentTarget.contains($event.relatedTarget) && (open = false)
        "
      >
        <Search :size="17" /><input
          ref="field"
          v-model="term"
          placeholder="Search fighters, events or cities"
          aria-label="Global search"
          @focus="open = true"
          @input="open = true"
          @keydown.down.prevent="move(1)"
          @keydown.up.prevent="move(-1)"
          @keydown.enter.prevent="go"
          @keydown.esc="close"
        />
        <div v-if="open && term.trim()" class="suggest">
          <p v-if="!results.length">
            {{ s.loading ? "Loading…" : "No matches" }}
          </p>
          <RouterLink
            v-for="(r, i) in results"
            :key="r.path"
            :class="{ chosen: i === active }"
            :to="r.path"
            @click="close"
            ><Portrait v-if="!r.location" :id="r.id" :size="24" />{{ r.name }}
            <small>{{ r.day || "Fighter" }}</small></RouterLink
          >
        </div>
      </div>
      <RouterLink to="/explore">Atlas</RouterLink
      ><RouterLink to="/titles">Titles</RouterLink>
      <RouterLink v-if="s.user?.admin" to="/admin">Admin</RouterLink>
      <button
        v-if="install"
        @click="
          install.prompt();
          install = null;
        "
        aria-label="Install app"
      >
        <Download :size="18" />
      </button>
      <button @click="dark = !dark" aria-label="Dark mode" :aria-pressed="dark">
        <Sun v-if="dark" :size="18" /><Moon v-else :size="18" />
      </button>
    </div>
  </div>
</template>
