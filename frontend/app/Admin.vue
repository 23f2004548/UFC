<script setup>
import { ref, computed } from "vue";
import { useSeason } from "./store";
import photos from "./portraits.json";
import rankings from "./rankings.json";
const s = useSeason(),
  q = ref(""),
  mode = ref("Mapped");
const entries = computed(() =>
  s.roster.filter(
    (f) =>
      f.name.toLowerCase().includes(q.value.trim().toLowerCase()) &&
      (mode.value === "Hidden"
        ? s.hidden.includes(f.id)
        : mode.value === "Mapped"
          ? !!photos[f.id]
          : !photos[f.id]),
  ),
);
</script>
<template>
  <h1>Data management</h1>
  <section v-if="s.user?.admin">
    <div class="panel breakdown">
      <div>
        <b>{{ s.coverage.bouts }}</b> bouts
      </div>
      <div>
        Archive checked <b>{{ s.revision?.checked }}</b>
      </div>
      <div>
        Media rankings <b>{{ rankings.media.updated }}</b>
      </div>
      <div>
        Photo gaps <b>{{ s.roster.length - Object.keys(photos).length }}</b>
      </div>
    </div>
    <h2>Portrait review</h2>
    <p>
      Hide inaccurate images for every visitor. You can restore them under
      Hidden.
    </p>
    <div class="controls">
      <input
        v-model="q"
        aria-label="Filter fighters"
        placeholder="Fighter"
      /><select v-model="mode" aria-label="Photo status">
        <option>Mapped</option>
        <option>Missing</option>
        <option>Hidden</option>
      </select>
    </div>
    <p>{{ entries.length }} matches · Showing up to 50</p>
    <div class="panel">
      <div class="cardline" v-for="f in entries.slice(0, 50)" :key="f.id">
        <strong><Portrait :id="f.id" />{{ f.name }}</strong>
        <a v-if="photos[f.id]" :href="photos[f.id].page">Credit ↗</a>
        <button
          class="more"
          v-if="photos[f.id] || s.hidden.includes(f.id)"
          @click="
            s.change(
              'admin/hidden/' + f.id,
              s.hidden.includes(f.id) ? 'DELETE' : 'PUT',
            )
          "
        >
          {{ s.hidden.includes(f.id) ? "Restore" : "Hide" }}
        </button>
      </div>
    </div>
  </section>
  <p v-else>Administrator access required.</p>
</template>
