<script setup>
import Career from "./Career.vue";
import { defineAsyncComponent } from "vue";
const RankGraph = defineAsyncComponent(() => import("./RankGraph.vue"));
import Trends from "./Trends.vue";
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { Search, ArrowRight } from "@lucide/vue";
import { api, date, rates, divisions } from "./fighter";

import { useSeason } from "./store";
const s = useSeason(),
  division = ref("");
const route = useRoute(),
  router = useRouter();
const { kind, slug } = route.params;
division.value = route.query.division || "";
const fighters = kind === "fighters";
const result = ref(),
  error = ref(""),
  busy = ref(false);
const search = ref(route.query.q || ""),
  year = ref(route.query.year || "");
const page = computed(() => Number(route.query.page) || 1);
const item = computed(() => result.value?.item);
const coverage = computed(() => result.value?.coverage);
const years = computed(() =>
  Array.from(
    {
      length:
        1 +
        Number(coverage.value.last.slice(0, 4)) -
        Number(coverage.value.first.slice(0, 4)),
    },
    (_, i) => Number(coverage.value.last.slice(0, 4)) - i,
  ),
);
function score(f) {
  return f.W + "–" + f.L + "–" + f.D + (f.NC ? " · " + f.NC + " NC" : "");
}
function path(type, id) {
  return "/history/" + type + "/" + id;
}
function list(n) {
  router.replace({
    path: route.path,
    query: {
      q: search.value || undefined,
      year: year.value || undefined,
      division: division.value || undefined,
      page: n === 1 ? undefined : n,
    },
  });
}
watch([search, year, division], (_, old, cleanup) => {
  const t = setTimeout(() => list(1), 220);
  cleanup(() => clearTimeout(t));
});
let sequence = 0;
async function load() {
  const token = ++sequence;
  busy.value = true;
  error.value = "";
  try {
    const data = await api(
      "history/" +
        kind +
        (slug
          ? "/" + encodeURIComponent(slug)
          : "?" + new URLSearchParams(route.query)),
    );
    if (
      token !== sequence ||
      route.name !== "History" ||
      route.params.kind !== kind ||
      route.params.slug !== slug
    )
      return;
    result.value = data;
    const title = data.item?.name || "UFC " + kind;
    document.title = title + " · Roundbook";
    document.querySelector("meta[name=description]").content =
      title + " · Historical UFC results through " + data.coverage.last;
  } catch (e) {
    if (token === sequence) error.value = e.message;
  } finally {
    if (token === sequence) busy.value = false;
  }
}
watch(() => route.fullPath, load, { immediate: true });
</script>
<template>
  <div v-if="error" role="alert" class="panel">
    {{ error }} <button class="btn" @click="load">Retry</button>
    <RouterLink to="/">Return to archive</RouterLink>
  </div>
  <div v-else-if="!result" role="status" class="skeleton animate-pulse">
    Loading UFC history…
  </div>
  <section v-else class="archive">
    <template v-if="!item">
      <div class="hero">
        <div class="kicker">
          Historical results · {{ date(coverage.first) }} –
          {{ date(coverage.last) }}
        </div>
        <h1>{{ fighters ? "Fighters" : "Event results" }}</h1>
        <div class="meta">
          {{ coverage.bouts.toLocaleString("en-US") }} bouts ·
          {{ coverage.events }} events ·
          {{ coverage.fighters.toLocaleString("en-US") }} fighter entries
        </div>
      </div>
      <div class="heading">
        <div class="tabs">
          <RouterLink
            v-for="t in ['fighters', 'events']"
            :key="t"
            :to="'/history/' + t"
            :class="['btn', kind === t ? '' : 'dark']"
            >{{ t === "fighters" ? "Fighters" : "Events" }}</RouterLink
          >
        </div>
        <div class="controls">
          <label class="search"
            ><Search :size="18" /><input
              type="search"
              aria-label="Search archive"
              :placeholder="
                fighters ? 'Name or nickname' : 'Event, city or fighter'
              "
              v-model="search"
          /></label>
          <select aria-label="Filter by year" v-model="year">
            <option value="">All years</option>
            <option v-for="y in years" :key="y">{{ y }}</option></select
          ><select aria-label="Division" v-model="division">
            <option value="">All divisions</option>
            <option v-for="d in divisions" :key="d">{{ d }}</option>
          </select>
        </div>
      </div>
      <p class="caption" role="status">
        {{ busy ? "Searching…" : result.total + " matches" }} ·
        {{
          fighters
            ? "UFC totals across all years · W–L–D · NC"
            : "Most recent first"
        }}
      </p>
      <div class="panel" :class="{ cards: !fighters }">
        <RouterLink
          v-for="r in result.items"
          :key="r.id"
          :to="path(kind, r.id)"
          class="entry"
          :class="{ poster: !fighters }"
        >
          <Portrait v-if="fighters" :id="r.id" :size="52" />
          <div class="entry-title">
            <strong>{{ r.name }}</strong><small>{{
              fighters
                ? "Last bout · " + date(r.day)
                : date(r.day) + " · " + r.location
            }}</small>
          </div>
          <span v-if="r.pairing" class="poster-pair">
            <Portrait
              v-for="id in r.pairing"
              :key="id"
              :id="id"
              :size="40"
              :title="s.people[id]?.name"
            />
          </span>
          <div class="numbers">
            <b>{{ fighters ? score(r) : r.count + " bouts" }}</b><small
              v-if="fighters"
              >{{ r.count }} bouts</small
            >
          </div>
          <ArrowRight :size="17" />
        </RouterLink>
        <p v-if="!result.total">No matches. Try a different name or year.</p>
        <div class="pager" v-if="result.total > 20">
          <button :disabled="page <= 1" @click="list(page - 1)">
            ← Previous
          </button>
          <span>{{ page }} / {{ Math.ceil(result.total / 20) }}</span>
          <button :disabled="page * 20 >= result.total" @click="list(page + 1)">
            Next →
          </button>
        </div>
      </div>
    </template>
    <template v-else>
      <RouterLink :to="'/history/' + kind" class="more"
        >← All {{ kind }}</RouterLink
      >
      <div class="heading" :class="fighters ? 'bio-title' : 'event-title'">
        <h1>
          <Portrait v-if="fighters" :id="item.id" :size="110" />{{ item.name }}
        </h1>
        <p v-if="!fighters">{{ date(item.day) }} · {{ item.location }}</p>
        <RouterLink
          class="feature-link"
          v-if="!fighters && item.fights.length"
          :to="'/fight/' + item.fights[0].id"
        >
          <span v-for="(id, i) in item.fights[0].ids" :key="id"
            ><Portrait :id="id" :size="44" />{{ item.fights[0].names[i] }}</span
          >
          <ArrowRight :size="16" />
        </RouterLink>
        <div class="flex gap-2 flex-wrap" v-if="fighters">
          <button
            class="btn dark"
            :aria-pressed="s.saved(item.id)"
            @click="s.user ? s.toggle(item.id) : router.push('/account')"
          >
            {{ s.saved(item.id) ? "Saved" : "Save fighter" }}
          </button>
          <RouterLink
            class="btn"
            :to="{
              path: '/compare',
              query: {
                a: item.id,
                b:
                  item.id === 'conor-mcgregor'
                    ? 'khabib-nurmagomedov'
                    : 'conor-mcgregor',
              },
            }"
            >Compare</RouterLink
          >
        </div>
      </div>
      <template v-if="fighters">
        <p>
          UFC only · {{ item.fights.length }} bouts in this archive · excludes
          other promotions
        </p>
        <div class="tiles">
          <div
            v-for="(label, k) in {
              W: 'Wins',
              L: 'Losses',
              D: 'Draws',
              NC: 'No contests',
            }"
            :key="k"
          >
            <small>{{ label }}</small>
            <h2>{{ item[k] }}</h2>
          </div>
        </div>
        <section class="columns">
          <div>
            <h2>Fighter profile</h2>
            <div class="panel">
              <h3 v-if="item.bio.nickname">“{{ item.bio.nickname }}”</h3>
              <div
                v-for="(label, k) in {
                  height: 'Height',
                  weight: 'Listed weight',
                  reach: 'Reach',
                  stance: 'Stance',
                  dob: 'Born',
                }"
                :key="k"
                class="stat"
              >
                {{ label }} <b>{{ item.bio[k] || "—" }}</b>
              </div>
              <div class="stat">
                <span>Latest results · newest first</span>
                <div class="flex gap-1">
                  <span
                    v-for="(v, i) in item.form"
                    :key="i"
                    class="badge"
                    :class="v"
                    >{{ v }}</span
                  >
                </div>
              </div>
              <div class="stat">
                Wins by method
                <b
                  >{{ item.ko }} KO/TKO · {{ item.submission }} SUB ·
                  {{ item.decision }} DEC
                  <template v-if="item.other"
                    >· {{ item.other }} other</template
                  ></b
                >
              </div>
            </div>
          </div>
          <div>
            <h2>Performance</h2>
            <div class="panel">
              <div class="caption">
                {{ item.measured }} of {{ item.fights.length }} bouts with round
                data
              </div>
              <div class="metric" v-for="(label, k) in rates" :key="k">
                <div class="flex justify-between">
                  {{ label
                  }}<b>{{
                    item.stats[k] == null ? "—" : item.stats[k] + "%"
                  }}</b>
                </div>
                <div class="meter">
                  <i :style="{ width: (item.stats[k] || 0) + '%' }" />
                </div>
              </div>
              <small
                >Accuracy uses landed / attempted. Defense uses the share of
                opposing attempts stopped. Strikes are significant
                strikes.</small
              >
            </div>
          </div>
        </section>
      </template>

      <Career v-if="fighters" :fighter="item" />
      <RankGraph v-if="fighters" :id="item.id" />
      <Trends v-if="fighters" :fighter="item" :key="item.id" />
      <h2>{{ fighters ? "Fight history" : "Event results" }}</h2>
      <div class="panel">
        <article v-for="b in item.fights" :key="b.id" class="entry">
          <div>
            <template v-if="fighters">
              <small
                >{{ date(b.day) }} ·
                <RouterLink :to="path('events', b.eventId)">{{
                  b.event
                }}</RouterLink></small
              >
              <div class="pair">
                <span class="badge" :class="b.outcomes[b.side]">{{
                  b.outcomes[b.side]
                }}</span>
                <RouterLink :to="path('fighters', b.ids[1 - b.side])"
                  ><Portrait :id="b.ids[1 - b.side]" />{{
                    b.names[1 - b.side]
                  }}</RouterLink
                >
              </div>
            </template>
            <div class="pair" v-else>
              <template v-for="(name, i) in b.names" :key="b.ids[i]">
                <em v-if="i">vs</em>
                <RouterLink :to="path('fighters', b.ids[i])"
                  ><Portrait :id="b.ids[i]" />{{ name }}
                  <span class="badge" :class="b.outcomes[i]">{{
                    b.outcomes[i]
                  }}</span></RouterLink
                >
              </template>
            </div>
            <small
              >{{ b.division }} · {{ b.method }} · Round {{ b.round }} ·
              {{ b.time }}</small
            >
          </div>
          <RouterLink
            class="more"
            :to="'/fight/' + b.id"
            :aria-label="
              'Fight stats for ' + b.names.join(' vs ') + ' ' + b.day
            "
            >Stats <ArrowRight :size="16"
          /></RouterLink>
        </article>
      </div>
    </template>
    <small class="credit"
      >Through {{ date(coverage.last) }} ·
      <a
        href="https://github.com/Greco1899/scrape_ufc_stats/tree/32a944381ee622963a979cc40fa6a9c12d401f4e"
        >UFCStats via Greco1899</a
      >. Records are calculated from archived bouts. Name changes and source
      omissions can affect totals. NC means no contest.</small
    >
  </section>
</template>
<style scoped>
.archive .hero {
  margin-bottom: 24px;
  background: linear-gradient(
    113deg,
    #171a1f 60%,
    #49211e 60% 65%,
    #cc351b 65% 72%,
    #171a1f 72%
  );
}
.archive .hero h1 {
  max-width: none;
}
.archive .hero em {
  font-size: inherit;
  vertical-align: baseline;
}
.controls select {
  width: auto;
  margin-top: 0;
}
.entry,
.pager,
.pair {
  display: flex;
  align-items: center;
  gap: 14px;
}
.entry {
  padding: 17px 0;
  border-bottom: 1px solid var(--rule);
  justify-content: space-between;
}
.entry:first-child {
  padding-top: 0;
}
.entry:last-child {
  border: 0;
  padding-bottom: 0;
}
.entry svg {
  flex: none;
}
.numbers {
  margin-left: auto;
  text-align: right;
  white-space: nowrap;
}
.pair {
  font-weight: 700;
  font-size: 1.12rem;
  flex-wrap: wrap;
  margin: 6px 0;
}
.badge {
  display: inline-block;
  text-align: center;
  background: #eee;
  border-radius: 4px;
  padding: 3px 7px;
  font-size: 0.8rem;
}
.W {
  color: #086133;
  background: #dbf7e6;
}
.L {
  color: #9e160f;
  background: #ffe7df;
}
.pager {
  justify-content: space-between;
  padding-top: 18px;
  font-weight: 600;
}
button:disabled {
  color: #757575;
  cursor: default;
}
.credit {
  margin-top: 25px;
}
.credit a,
small a {
  text-decoration: underline;
}
@media (max-width: 720px) {
  .archive .hero {
    background: #171a1f;
  }
  .controls,
  .controls .search {
    width: 100%;
  }
  .entry {
    font-size: 0.94rem;
    gap: 8px;
  }
  .pair {
    gap: 7px;
  }
}
</style>
