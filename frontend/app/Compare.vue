<script setup>
import Radar from "./Radar.vue";
import { ref, computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api, score, rates } from "./fighter";
import { useSeason } from "./store";
const s = useSeason(),
  route = useRoute(),
  router = useRouter();
const ids = ref([
  route.query.a || "khabib-nurmagomedov",
  route.query.b || "conor-mcgregor",
]);
const names = ref(ids.value.map((id) => s.people[id]?.name || "")),
  pair = ref([]),
  error = ref("");
const previous = computed(
  () => pair.value[0]?.fights.filter((b) => b.ids.includes(ids.value[1])) || [],
);
let sequence = 0;
function submit() {
  const selected = names.value.map(
    (n) =>
      s.roster.find((f) => f.name.toLowerCase() === n.trim().toLowerCase())?.id,
  );
  if (!selected.every(Boolean) || selected[0] === selected[1]) {
    error.value = "Choose two different names from the roster.";
    return;
  }
  router.push({ path: "/compare", query: { a: selected[0], b: selected[1] } });
}
watch(
  () => route.fullPath,
  async () => {
    if (route.path != "/compare") return;
    const token = ++sequence;
    ids.value = [
      route.query.a || "khabib-nurmagomedov",
      route.query.b || "conor-mcgregor",
    ];
    names.value = ids.value.map((id) => s.people[id]?.name || "");
    error.value = "";
    pair.value = [];
    try {
      const data = await Promise.all(
        ids.value.map((id) =>
          api("history/fighters/" + encodeURIComponent(id)),
        ),
      );
      if (token === sequence) pair.value = data.map((r) => r.item);
    } catch (e) {
      error.value = e.message;
    }
  },
  { immediate: true },
);
</script>
<template>
  <h1>Compare fighters</h1>
  <form class="controls" @submit.prevent="submit">
    <label v-for="i in [0, 1]" :key="i"
      >Fighter {{ i + 1
      }}<input
        list="roster"
        v-model="names[i]"
        required
        @focus="$event.target.select()"
    /></label>
    <datalist id="roster">
      <option v-for="f in s.roster" :key="f.id" :value="f.name" />
    </datalist>
    <button class="btn">Compare</button>
  </form>
  <p v-if="error" class="warning" role="alert">{{ error }}</p>
  <section v-else-if="pair.length" class="panel mt-5">
    <div class="duel">
      <RouterLink :to="'/history/fighters/' + ids[0]"
        ><strong class="compare-name"
          ><Portrait :id="pair[0].id" :size="78" />{{ pair[0].name }}</strong
        ></RouterLink
      ><span>UFC only</span
      ><RouterLink :to="'/history/fighters/' + ids[1]"
        ><strong class="compare-name"
          ><Portrait :id="pair[1].id" :size="78" />{{ pair[1].name }}</strong
        ></RouterLink
      >
    </div>
    <div class="duel">
      <b>{{ score(pair[0]) }}</b>Record<b>{{ score(pair[1]) }}</b>
    </div>
    <Radar :pair="pair" :key="ids.join()" />
    <div
      class="duel"
      v-for="(l, k) in {
        ko: 'KO / TKO wins',
        submission: 'Submissions won',
        decision: 'Decisions won',
        measured: 'Bouts with stats',
      }"
      :key="k"
    >
      <b>{{ pair[0][k] }}</b>{{ l }}<b>{{ pair[1][k] }}</b>
    </div>
    <div
      class="duel"
      v-for="(l, k) in {
        ...rates,
        sig: 'Significant strikes',
        td: 'Takedowns',
        kd: 'Knockdowns',
      }"
      :key="k"
    >
      <b>{{
        pair[0].stats[k] == null
          ? "—"
          : pair[0].stats[k] + (rates[k] ? "%" : "")
      }}</b>{{ l }}
      <b>{{
        pair[1].stats[k] == null
          ? "—"
          : pair[1].stats[k] + (rates[k] ? "%" : "")
      }}</b>
    </div>
    <h3>Previous meetings</h3>
    <RouterLink
      v-for="b in previous"
      :key="b.id"
      :to="'/fight/' + b.id"
      class="more"
      >{{ b.event }} · {{ b.day }} →</RouterLink
    >
    <p v-if="!previous.length">No meetings in this archive.</p>
  </section>
</template>
