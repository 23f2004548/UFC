<script setup>
import { computed, ref, watch } from "vue";
import { useSeason } from "./store";
import portraits from "./portraits.json";
const s = useSeason(),
  kind = ref("photo"),
  id = ref(""),
  value = ref(""),
  source = ref(""),
  message = ref(""),
  missing = ref(true);
const absent = computed(() =>
  s.roster.filter((f) => !portraits[f.id] && !s.edits["photo:" + f.id]),
);
const key = computed(() => kind.value + ":" + id.value);
watch(kind, () => (id.value = ""));
watch(key, () => {
  const previous = s.edits[key.value];
  value.value = previous?.value || "";
  source.value = previous?.source || "";
  message.value = "";
});
async function save(method) {
  if (!id.value) return;
  if (
    await s.change("admin/" + kind.value + "/" + id.value, method, {
      value: value.value,
      source: source.value,
    })
  ) {
    missing.value = false;
    message.value = method === "PUT" ? "Published" : "Correction removed";
  }
}
</script>
<template>
  <h1>Data desk</h1>
  <section class="lab" v-if="s.user?.admin">
    <h2>{{ s.coverage.events }} events · {{ s.coverage.fighters }} fighters</h2>
    <p>
      Latest card {{ s.coverage.last }} · {{ absent.length }} missing portraits
      · {{ Object.keys(s.edits).length }} editorial records
    </p>
    <div class="grouped">
      <button :class="{ btn: kind === 'photo' }" @click="kind = 'photo'">
        Portraits</button
      ><button :class="{ btn: kind === 'title' }" @click="kind = 'title'">
        Title decisions
      </button>
    </div>
    <form @submit.prevent="save('PUT')">
      <label v-if="kind === 'photo'"
        ><input type="checkbox" v-model="missing" @change="id = ''" /> Missing
        portraits only</label
      >
      <select v-model="id" required aria-label="Record">
        <option value="" disabled>Choose a record</option>
        <template v-if="kind === 'photo'"
          ><option
            v-for="f in missing ? absent : s.roster"
            :key="f.id"
            :value="f.id"
          >
            {{ f.name }}
          </option></template
        >
        <template v-else
          ><option v-for="b in s.atlas.titles" :value="b.id" :key="b.id">
            {{ b.day }} {{ b.names.join(" vs ") }}
          </option></template
        >
      </select>
      <label v-if="kind === 'photo'"
        >Licensed Commons image URL <input type="url" required v-model="value"
      /></label>
      <label v-else
        >Official result
        <select v-model="value" required>
          <option
            v-for="v in [
              'Defense',
              'New champion',
              'Vacant',
              'Retained',
              'No decision',
            ]"
            :key="v"
          >
            {{ v }}
          </option>
        </select></label
      >
      <label
        >{{ kind === "photo" ? "Commons file page" : "Official source" }}
        <input type="url" required v-model="source"
      /></label>
      <div class="grouped">
        <button class="btn">Publish</button
        ><button v-if="s.edits[key]" type="button" @click="save('DELETE')">
          Remove correction
        </button>
      </div>
      <p role="status">{{ message }}</p>
    </form>
  </section>
  <p v-else>
    Sign in with an administrator account to manage portraits and title results.
  </p>
</template>
