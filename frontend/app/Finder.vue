<script setup>
import { computed, ref, watch } from "vue";
import { useSeason } from "./store";
import { api } from "./fighter";
import { useRoute, useRouter } from "vue-router";
const s = useSeason(),
  router = useRouter(),
  route = useRoute(),
  q = ref(""),
  events = ref([]),
  active = ref(0),
  opened = ref(false);
const norm = (t) =>
  t
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
const results = computed(() =>
  ["fighters", "events"].flatMap((k) =>
    (k === "fighters" ? s.roster : events.value)
      .filter((f) => norm(f.name).includes(norm(q.value)))
      .slice(0, 5)
      .map((f) => ({ ...f, to: "/history/" + k + "/" + f.id })),
  ),
);
async function open() {
  opened.value = true;
  if (!events.value.length)
    try {
      events.value = (await api("history/explore")).events;
    } catch {}
}
function move(n) {
  active.value =
    (active.value + n + results.value.length) % (results.value.length || 1);
}
function go() {
  const item = results.value[active.value];
  if (item) router.push(item.to);
  close();
}
function close() {
  opened.value = false;
  q.value = "";
}
watch(q, () => (active.value = 0));
watch(() => route.fullPath, close);
</script>
<template>
  <div
    class="finder"
    @focusout="!$event.currentTarget.contains($event.relatedTarget) && close()"
  >
    <input
      aria-label="Search fighters and events"
      type="search"
      placeholder="Search fighters or events"
      v-model="q"
      @focus="open"
      @input="opened = true"
      @keydown.down.prevent="move(1)"
      @keydown.up.prevent="move(-1)"
      @keydown.enter.prevent="go"
      @keydown.esc="close"
    />
    <div v-if="opened && q.trim()" class="suggest panel">
      <RouterLink
        v-for="(f, i) in results"
        :key="f.to"
        :class="{ chosen: i === active }"
        :to="f.to"
        @click="close"
        @mousedown.prevent
        ><Portrait v-if="!f.location" :id="f.id" />{{ f.name }}
        <small>{{ f.location ? f.day : "Fighter" }}</small></RouterLink
      >
      <p v-if="!results.length">No matches</p>
    </div>
  </div>
</template>
<style scoped>
.finder {
  position: relative;
  flex: 1;
  max-width: 540px;
}
.finder input {
  width: 100%;
  height: 38px;
}
.suggest {
  position: absolute;
  top: 42px;
  width: min(520px, 86vw);
  max-height: 62vh;
  overflow: auto;
  z-index: 50;
  color: #16191d;
  box-shadow: 0 10px 30px #0003;
}
.suggest a {
  padding: 10px;
  display: flex;
  align-items: center;
  gap: 5px;
}
small {
  margin-left: auto;
}
.chosen,
.suggest a:hover {
  background: #e9573429;
}
</style>
