<script setup>
import { fixtures, stories } from "./editorial";
import { date, api } from "./fighter";
import { useRoute } from "vue-router";
import { ArrowUpRight } from "@lucide/vue";
const route = useRoute();
import { ref, computed, onUnmounted } from "vue";
import { useSeason } from "./store";
const s = useSeason();
const now = ref(Date.now());
const hosted = import.meta.env.VITE_CLOUD === "1";
const feed = ref({}),
  stale = ref(false);
async function refresh() {
  if (!hosted || document.hidden || route.name !== "Schedule") return;
  try {
    const { edits } = await api("editorial");
    feed.value = Object.fromEntries(
      Object.entries(edits)
        .filter(([key]) => key.startsWith("round:"))
        .reverse(),
    );
    stale.value = false;
  } catch {
    stale.value = true;
  }
}
function describe(text) {
  const [status, time] = text.split(" · ");
  return (
    (status.startsWith("Winner ")
      ? "Winner · " + (s.people[status.slice(7)]?.name || status.slice(7))
      : status) +
    " · " +
    new Date(time).toLocaleString()
  );
}
refresh();
const update = setInterval(refresh, 60000);
onUnmounted(() => clearInterval(update));
const clock = setInterval(() => (now.value = Date.now()), 1000);
onUnmounted(() => clearInterval(clock));
const upcoming = computed(() =>
  fixtures.filter((f) => f.start + 6 * 3600000 > now.value),
);
function countdown(start) {
  const seconds = Math.ceil((start - now.value) / 1000);
  if (seconds <= 0) return "Scheduled start passed · Check results";
  return (
    Math.floor(seconds / 86400) +
    "d " +
    [
      Math.floor(seconds / 3600) % 24,
      Math.floor(seconds / 60) % 60,
      seconds % 60,
    ]
      .map((n) => String(n).padStart(2, "0"))
      .join(":")
  );
}
</script>
<template>
  <section v-if="route.name === 'News'">
    <h1>UFC news</h1>
    <p>Selected reporting from UFC.com · Updated 19 Dec 2026</p>
    <div class="panel">
      <a
        v-for="[title, desc, slug, tag] in stories"
        :key="slug"
        class="story"
        :href="'https://www.ufc.com/news/' + slug"
        ><span class="caption">{{ tag }}</span>
        <h3>{{ title }} <ArrowUpRight /></h3>
        {{ desc }}</a
      >
    </div>
    <a class="more mt-5" href="https://www.ufc.com/news"
      >Latest reporting on UFC.com ↗</a
    >
  </section>
  <section v-else>
    <h1>Fight schedule</h1>
    <p>
      Selected announced main events · Eastern dates as of 19 Dec 2026. Matchups
      may change.
    </p>
    <p v-if="!upcoming.length">No upcoming main cards in this snapshot.</p>
    <div class="panel">
      <div
        class="fixture fixture-poster"
        v-for="{ day, title, venue, city, ids, start, url } in upcoming"
        :key="day"
      >
        <div>
          <b>{{ date(day) }} ET</b><small>{{ countdown(start) }}</small>
        </div>
        <div>
          <h3>
            <template v-for="(id, i) in ids" :key="id"
              ><em v-if="i">vs</em
              ><RouterLink :to="'/history/fighters/' + id"
                ><Portrait :id="id" :size="48" />{{
                  title.split(" vs ")[i]
                }}</RouterLink
              ></template
            >
          </h3>
          <small>{{ venue }} · {{ city }}</small>
          <small
            >Main card ·
            {{
              new Date(start).toLocaleString(undefined, {
                dateStyle: "medium",
                timeStyle: "short",
              })
            }}
            local time</small
          >
          <small v-if="ids.some((id) => s.saved(id))">★ Saved fighter</small>
        </div>
        <a :href="url" class="more">Official card &amp; live coverage ↗</a>
      </div>
    </div>
    <section v-if="hosted" class="panel p-4 my-4">
      <h2>Round desk</h2>
      <p>
        Manual updates from official event pages · Checks every minute while
        open.
      </p>
      <p v-if="stale" role="alert">
        Refresh failed. Previous reports may be out of date.
      </p>
      <p v-else-if="!Object.keys(feed).length">No round reports published.</p>
      <div aria-live="polite">
        <a
          class="cardline"
          v-for="(entry, key) in feed"
          :key="key"
          :href="entry.source"
          >{{
            fixtures.find((f) => f.day === key.slice(6))?.title || key.slice(6)
          }}
          · {{ describe(entry.value) }} ↗</a
        >
      </div>
    </section>
    <h2>Latest published results</h2>
    <p>
      Archive through {{ s.coverage.last }} · Checked
      {{ s.revision?.checked }} · Select a fight for recorded rounds. Live
      coverage opens on UFC.com.
    </p>
    <div class="panel">
      <RouterLink
        class="cardline"
        v-for="bout in s.events[0].fights"
        :key="bout.id"
        :to="'/fight/' + bout.id"
      >
        <strong>{{ bout.names.join(" vs ") }}</strong><span
          >{{ bout.method }} · R{{ bout.round }}</span
        ></RouterLink
      >
    </div>
    <a class="more mt-5" href="https://www.ufc.com/events"
      >Full schedule and start times on UFC.com ↗</a
    >
  </section>
</template>
