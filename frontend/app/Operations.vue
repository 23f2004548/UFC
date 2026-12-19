<script setup>
import { computed, onMounted, ref } from "vue";
const state = ref(null),
  error = ref(""),
  busy = ref(false);
async function refresh() {
  busy.value = true;
  error.value = "";
  try {
    const response = await fetch("/api/metrics", { cache: "no-store" });
    if (!response.ok) throw new Error();
    state.value = await response.json();
  } catch {
    error.value =
      "Unable to refresh activity. Any figures shown are from the previous check.";
  } finally {
    busy.value = false;
  }
}
onMounted(refresh);
const days = computed(() => {
  if (!state.value) return [];
  const { today, metrics } = state.value;
  return Array.from({ length: 7 }, (_, i) => {
    const day = new Date(Date.parse(today + "T00:00:00Z") - i * 86400000)
      .toISOString()
      .slice(0, 10);
    const total = (kind) =>
      metrics.find((r) => r.day === day && r.kind === kind)?.total ?? 0;
    return { day, views: total("view"), errors: total("error") };
  });
});
const peak = computed(() => Math.max(1, ...days.value.map((r) => r.views)));
const sum = (key) => days.value.reduce((acc, r) => acc + r[key], 0);
</script>
<template>
  <section class="panel ops" aria-label="Site operations">
    <div class="heading">
      <h2>Last 7 days</h2>
      <button class="more" :disabled="busy" @click="refresh">
        {{ busy ? "Checking…" : "Refresh" }}
      </button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
    <template v-if="state">
      <div class="numbers">
        <div>
          <strong>{{ sum("views") }}</strong> Page views
        </div>
        <div>
          <strong>{{ sum("errors") }}</strong> Browser errors
        </div>
        <div>
          <strong>{{ state.backups.length }} / 7</strong> Daily snapshots
        </div>
      </div>
      <p role="status">
        {{
          state.backups[0]?.day === state.today
            ? "Today’s snapshot is available."
            : "Today’s snapshot is missing. Check the uptime workflow."
        }}
      </p>
      <table>
        <caption>
          Recorded activity by UTC date
        </caption>
        <thead>
          <tr>
            <th>Date</th>
            <th>Views</th>
            <th>Errors</th>
            <th>Saved</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in days" :key="r.day">
            <th scope="row">{{ r.day.slice(5) }}</th>
            <td>
              <progress :value="r.views" :max="peak" aria-hidden="true" />
              {{ r.views }}
            </td>
            <td>{{ r.errors }}</td>
            <td>
              {{ state.backups.some((b) => b.day === r.day) ? "Yes" : "—" }}
            </td>
          </tr>
        </tbody>
      </table>
      <small
        >Includes today. Zero means no counts received. Repeat visits count
        separately.</small
      >
    </template>
  </section>
</template>
<style scoped>
.ops {
  padding: 16px;
  margin: 18px 0;
}
.numbers {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  margin: 14px 0;
}
strong {
  display: block;
  font: 700 32px var(--display);
}
caption {
  text-align: left;
  margin: 10px 0;
}
table {
  width: 100%;
  font-size: 14px;
}
td,
th {
  text-align: left;
  padding: 7px 2px;
  border-bottom: 1px solid var(--rule);
}
progress {
  width: clamp(24px, 10vw, 140px);
  height: 10px;
  accent-color: var(--accent);
}
</style>
