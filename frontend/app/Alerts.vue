<script setup>
import { computed, ref } from "vue";
import { useSeason } from "./store";
import { fixtures } from "./editorial";
import rankings from "./rankings.json";
const s = useSeason();
const key = "roundbook-read:" + s.user.username;
function read() {
  try {
    return JSON.parse(localStorage.getItem(key) || "[]");
  } catch {
    return [];
  }
}
const seen = ref(read());
const filter = ref("All");
try {
  filter.value = localStorage.alertFilter || "All";
} catch {}
function persist() {
  try {
    localStorage.alertFilter = filter.value;
  } catch {}
}
const unread = computed(() => {
  const notes = [];
  for (const id of s.user.favorites) {
    const name = s.people[id]?.name;
    if (!name) continue;
    for (const f of fixtures)
      if (f.ids.includes(id) && f.start > Date.now())
        notes.push({
          id: id + f.title + f.start,
          text: f.title + " · " + new Date(f.start).toLocaleString(),
          to: "/schedule",
        });
    for (const event of s.events)
      for (const b of event.fights)
        if (b.ids.includes(id))
          notes.push({
            id: id + b.id,
            text: name + " · Result available · " + event.day,
            to: "/fight/" + b.id,
          });
    for (const [division, rows] of Object.entries(rankings.media.lists)) {
      const r = rows.find((row) => row.id === id);
      if (r?.change)
        notes.push({
          id: id + division + rankings.media.updated,
          text:
            name +
            " · " +
            division +
            " " +
            r.change +
            " · " +
            rankings.media.updated,
          to: "/rankings",
        });
    }
  }
  return notes.filter(
    (n) =>
      !seen.value.includes(n.id) &&
      (filter.value === "All" || n.to.startsWith(filter.value)),
  );
});
function dismiss() {
  seen.value = [...seen.value, ...unread.value.map((n) => n.id)].slice(-1000);
  try {
    localStorage.setItem(key, JSON.stringify(seen.value));
  } catch {}
}
</script>
<template>
  <section class="panel p-4" v-if="s.user.favorites.length">
    <div class="heading">
      <h2>Notifications · {{ unread.length }}</h2>
      <button class="more" v-if="unread.length" @click="dismiss">
        Mark shown read
      </button>
    </div>
    <label
      >Show alerts
      <select v-model="filter" @change="persist">
        <option>All</option>
        <option value="/fight/">Results</option>
        <option value="/schedule">Upcoming fights</option>
        <option value="/rankings">Rank changes</option>
      </select></label
    ><small
      >Upcoming cards, latest six events and ranking changes · Read status on
      this device</small
    >
    <RouterLink class="cardline" v-for="n in unread" :key="n.id" :to="n.to"
      >{{ n.text }} →</RouterLink
    >
  </section>
</template>
