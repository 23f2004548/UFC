<script setup>
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { Search } from "@lucide/vue";
import FighterRow from "./FighterRow.vue";
import { useSeason, useDelay } from "./store";
import { filter } from "./fighter";
const store = useSeason(),
  router = useRouter(),
  query = ref(""),
  division = ref("");
const term = useDelay(query);
const results = computed(() => filter(store.rows, term.value, division.value));
function save(slug) {
  if (store.user) store.toggle(slug);
  else router.push("/account");
}
</script>
<template>
  <div class="heading">
    <h1>Rankings</h1>
    <label class="search"
      ><Search :size="18" /><input
        v-model="query"
        type="search"
        placeholder="Fighter, nickname or country"
        aria-label="Search fighters"
    /></label>
  </div>
  <div class="tabs">
    <button
      v-for="d in ['', ...store.divisions]"
      :key="d"
      :aria-pressed="division === d"
      @click="division = d"
    >
      {{ d || "All divisions" }}
    </button>
  </div>
  <div class="panel">
    <div class="caption">Division rank · Career W–L–D · Current streak</div>
    <FighterRow v-for="f in results" :key="f.slug" :fighter="f" @save="save" />
    <p v-if="!results.length" role="status">
      No matches. Try a different name or division.
    </p>
  </div>
</template>
