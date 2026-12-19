import { defineStore } from "pinia";
import { api } from "./fighter";
export const useSeason = defineStore("archive", {
  state: () => ({
    atlas: { events: [], titles: [] },
    edits: {},
    events: [],
    roster: [],
    coverage: null,
    measured: 0,
    revision: null,
    user: null,
    hidden: [],
    csrf: "",
    notice: "",
    error: "",
    loading: true,
  }),
  getters: {
    people: (s) => Object.fromEntries(s.roster.map((f) => [f.id, f])),
  },
  actions: {
    async load() {
      this.error = "";
      this.loading = true;
      try {
        this.$patch(await api("history/overview"));
      } catch (e) {
        this.error = e.message;
      } finally {
        this.loading = false;
      }
    },
    async session() {
      try {
        this.$patch(await api("session"));
      } catch {
        this.notice =
          "Account service unavailable. The public archive is still accessible.";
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
    saved(id) {
      return this.user?.favorites.includes(id) ?? false;
    },
    toggle(id) {
      return this.change("favorites/" + id, this.saved(id) ? "DELETE" : "PUT");
    },
  },
});
