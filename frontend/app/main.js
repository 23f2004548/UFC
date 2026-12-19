import Portrait from "./Portrait.vue";
import { createApp } from "vue";
import { createPinia } from "pinia";
import {
  createRouter,
  createWebHistory,
  createWebHashHistory,
} from "vue-router";
import "@fontsource-variable/inter";
import "@fontsource/barlow-condensed/700.css";
import "./style.css";
import "./lab.css";
import App from "./app.vue";
import Home from "./Home.vue";
const History = () => import("./History.vue");
const Fight = () => import("./Fight.vue");
const Rankings = () => import("./Rankings.vue");
const Compare = () => import("./Compare.vue");
const Schedule = () => import("./Schedule.vue");
const Account = () => import("./Account.vue");
const router = createRouter({
  history:
    import.meta.env.VITE_PUBLIC_ARCHIVE === "1"
      ? createWebHashHistory()
      : createWebHistory(),
  scrollBehavior: (to, from, saved) =>
    saved ||
    (to.path !== from.path || to.query.page !== from.query.page
      ? { top: 0 }
      : false),
  routes: [
    {
      path: "/titles",
      name: "Championships",
      component: () => import("./Titles.vue"),
    },
    {
      path: "/explore",
      name: "Fight atlas",
      component: () => import("./Atlas.vue"),
    },
    {
      path: "/admin",
      name: "Data desk",
      component: () => import("./Admin.vue"),
    },
    {
      path: "/credits",
      name: "Image credits",
      component: () => import("./Credits.vue"),
    },
    { path: "/", name: "Home", component: Home },
    {
      path: "/history/:kind(fighters|events)/:slug?",
      name: "History",
      component: History,
    },
    { path: "/fight/:id", name: "Fight center", component: Fight },
    { path: "/rankings", name: "Rankings", component: Rankings },
    { path: "/compare", name: "Compare", component: Compare },
    { path: "/schedule", name: "Schedule", component: Schedule },
    { path: "/news", name: "News", component: Schedule },
    { path: "/account", name: "My fighters", component: Account },
    {
      path: "/fighters/:slug?",
      redirect: (to) => "/history/fighters/" + (to.params.slug || ""),
    },
    {
      path: "/events/:slug?",
      redirect: (to) => "/history/events/" + (to.params.slug || ""),
    },
    {
      path: "/:pathMatch(.*)*",
      name: "Not found",
      component: { render: () => "Page not found. Choose a section above." },
    },
  ],
});
router.afterEach((to) => {
  document.title = to.name + " · Roundbook UFC";
  document.querySelector("meta[name=description]").content =
    "UFC results, athlete records, schedule and round statistics.";
});
createApp(App)
  .component("Portrait", Portrait)
  .use(createPinia())
  .use(router)
  .mount("#app");
