<script setup>
import licensed from "./portraits.json";
import { ref, computed, watch } from "vue";
import { useSeason } from "./store";
const s = useSeason(),
  q = ref("");
const photos = computed(() => ({
  ...licensed,
  ...Object.fromEntries(
    Object.entries(s.edits)
      .filter(([key]) => key.startsWith("photo:"))
      .map(([key, edit]) => [
        key.slice(6),
        {
          page: edit.source,
          artist: "Contributor and license on Commons",
          license: "See original file",
        },
      ]),
  ),
}));
const limit = ref(30);
watch(q, () => (limit.value = 30));
const filtered = computed(() =>
  Object.keys(photos.value)
    .filter((id) =>
      s.people[id]?.name.toLowerCase().includes(q.value.trim().toLowerCase()),
    )
    .sort(),
);
</script>
<template>
  <h1>Image credits</h1>
  <p>
    Fighter photos from Wikimedia Commons, resized and displayed as circular
    crops. Each image retains its listed license. Credit and original files are
    linked below. Initials indicate an unavailable portrait.
  </p>
  <p>
    The arena backdrop is an original AI-generated illustration. It does not
    depict a specific event or venue.
  </p>
  <label
    >Find a fighter<input
      v-model="q"
      type="search"
      placeholder="Search photo credits"
  /></label>
  <section class="panel mt-4">
    <div class="story" v-for="id in filtered.slice(0, limit)" :key="id">
      <RouterLink :to="'/history/fighters/' + id"
        ><Portrait :id="id" /><strong>{{
          s.people[id].name
        }}</strong></RouterLink
      >
      <p class="mt-2">{{ photos[id].artist }}</p>
      <a :href="photos[id].page" class="underline">Original file ↗</a> ·
      <a
        v-if="photos[id].licenseUrl"
        :href="photos[id].licenseUrl"
        class="underline"
        >{{ photos[id].license }} ↗</a
      >
      <template v-else>{{ photos[id].license }}</template>
    </div>
    <button
      v-if="filtered.length > limit"
      class="btn dark"
      @click="limit += 30"
    >
      Show more credits
    </button>
    <p v-if="!filtered.length">No matching photo credit.</p>
  </section>
</template>

<style scoped>
.story {
  overflow-wrap: anywhere;
}
input {
  max-width: 100%;
}
.story strong {
  display: inline;
}
</style>
