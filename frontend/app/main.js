import { createApp } from "vue";
import { createPinia } from "pinia";
import { createRouter, createWebHistory } from "vue-router";
import "@fontsource-variable/inter";
import "@fontsource/barlow-condensed/700.css";
import "./style.css";
import App from "./app.vue";
import History from "./History.vue";
import Home from "./Home.vue";
import Rankings from "./Rankings.vue";
import Profile from "./Profile.vue";
import Events from "./Events.vue";
import Analytics from "./Analytics.vue";
import Replay from "./Replay.vue";
import Account from "./Account.vue";

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: "/", redirect: "/history/fighters" },
    {
      path: "/history/:kind(fighters|events)/:slug?",
      name: "History",
      component: History,
    },
    { path: "/demo", name: "Overview", component: Home },
    { path: "/rankings", name: "Rankings", component: Rankings },
    { path: "/fighters/:slug", name: "Fighter", component: Profile },
    { path: "/events/:slug?", name: "Events", component: Events },
    { path: "/analytics", name: "Analytics", component: Analytics },
    { path: "/replay", name: "Replay", component: Replay },
    { path: "/account", name: "Account", component: Account },
    {
      path: "/:pathMatch(.*)*",
      name: "Not found",
      component: { render: () => "Page not found. Use the navigation above." },
    },
  ],
});
createApp(App).use(createPinia()).use(router).mount("#app");
