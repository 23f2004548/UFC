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
      path: "/lab",
      name: "Fight lab",
      component: () => import("./Insights.vue"),
    },
    {
      path: "/privacy",
      name: "Privacy",
      component: () => import("./Privacy.vue"),
    },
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
const verification = import.meta.env.VITE_GOOGLE_VERIFICATION;
if (verification) {
  const tag = document.createElement("meta");
  tag.name = "google-site-verification";
  tag.content = verification;
  document.head.appendChild(tag);
}
function metric(kind) {
  if (
    import.meta.env.VITE_CLOUD !== "1" ||
    navigator.doNotTrack === "1" ||
    navigator.globalPrivacyControl
  )
    return;
  try {
    if (localStorage.roundbookMetrics === "off") return;
    fetch("/api/metric/" + kind, {
      method: "PUT",
      headers: { "X-Roundbook": "1" },
    }).catch(() => {});
  } catch {}
}
window.addEventListener("error", () => metric("error"));
window.addEventListener("unhandledrejection", () => metric("error"));
router.onError(() => metric("error"));
router.afterEach((to) => {
  metric("view");
  document.title = to.name + " · Roundbook UFC";
  document.querySelector("meta[name=description]").content =
    to.name +
    " · Explore UFC results, athlete records, schedule and round statistics on Roundbook.";
});
createApp(App)
  .component("Portrait", Portrait)
  .use(createPinia())
  .use(router)
  .mount("#app");
