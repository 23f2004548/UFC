import { defineStore } from "pinia";
import { ref, watch } from "vue";
import { api } from "./fighter";
export const useSeason = defineStore("season", {
  state: () => ({
    rows: [],
    events: [],
    user: null,
    csrf: "",
    loading: true,
    error: "",
    notice: "",
  }),
  getters: {
    people: (s) => Object.fromEntries(s.rows.map((f) => [f.slug, f])),
    divisions: (s) =>
      [...new Set(s.rows.map((f) => f.division))].sort().reverse(),
    upcoming: (s) => s.events.filter((e) => e.upcoming).reverse(),
    finished: (s) => s.events.filter((e) => !e.upcoming),
  },
  actions: {
    async load() {
      this.loading = true;
      this.error = "";
      try {
        const [events, session] = await Promise.all([
          api("events"),
          api("session"),
        ]);
        const rows = [];
        for (let page = 1; ; page++) {
          const part = await api("fighters?size=100&page=" + page);
          rows.push(...part.items);
          if (rows.length >= part.total || !part.items.length) break;
        }
        this.rows = rows;
        this.events = events.items;
        this.$patch(session);
      } catch (e) {
        this.error = e.message;
      } finally {
        this.loading = false;
      }
    },
    async change(path, method = "POST", body) {
      this.notice = "";
      try {
        this.$patch(await api(path, method, body, this.csrf));
        return true;
      } catch (e) {
        this.notice = e.message;
        return false;
      }
    },
    saved(slug) {
      return this.user?.favorites.includes(slug) ?? false;
    },
    toggle(slug) {
      return this.change(
        "favorites/" + slug,
        this.saved(slug) ? "DELETE" : "PUT",
      );
    },
  },
});
export function useDelay(input) {
  const term = ref(input.value);
  watch(input, (value, _, cleanup) => {
    const timer = setTimeout(() => (term.value = value), 220);
    cleanup(() => clearTimeout(timer));
  });
  return term;
}
