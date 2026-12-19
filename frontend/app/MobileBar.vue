<script setup>
import {
  House,
  CalendarDays,
  ChartNoAxesColumn,
  Users,
  Menu,
  X,
} from "@lucide/vue";
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
const route = useRoute(),
  sheet = ref(null);
const tabs = [
  ["Home", "/", House],
  ["Events", "/schedule", CalendarDays],
  ["Fighters", "/history/fighters", Users],
  ["Ranks", "/rankings", ChartNoAxesColumn],
];
const extras = [
  ["Fight lab", "/lab"],
  ["Fight results", "/history/events"],
  ["Compare fighters", "/compare"],
  ["Championship history", "/titles"],
  ["Fight atlas", "/explore"],
  ["Saved fighters", "/account"],
  ["News", "/news"],
  ["Image credits", "/credits"],
];
watch(
  () => route.fullPath,
  () => sheet.value?.close(),
);
</script>
<template>
  <div class="phone" role="navigation" aria-label="Mobile navigation">
    <RouterLink v-for="[name, url, icon] in tabs" :key="url" :to="url"
      ><component :is="icon" :size="21" />{{ name }}</RouterLink
    >
    <button aria-haspopup="dialog" @click="sheet.showModal()">
      <Menu :size="21" />More
    </button>
  </div>
  <dialog ref="sheet" aria-label="More sections" @click.self="sheet.close()">
    <div>
      <div class="heading">
        <h2>Explore</h2>
        <button aria-label="Close sections" @click="sheet.close()">
          <X />
        </button>
      </div>
      <RouterLink
        v-for="[label, path] in extras"
        :key="path"
        :to="path"
        @click="sheet.close()"
        >{{ label }} <span>→</span></RouterLink
      >
    </div>
  </dialog>
</template>
<style scoped>
.phone {
  display: none;
}
dialog {
  border: 0;
  padding: 0;
  background: #19212d;
  color: #fff;
  margin: auto auto 0;
  width: min(100%, 520px);
  max-width: 100%;
  border-radius: 22px 22px 0 0;
  max-height: 85dvh;
}
dialog::backdrop {
  background: #080d16a6;
}
dialog > div {
  padding: 16px 24px calc(24px + env(safe-area-inset-bottom));
}
dialog a {
  display: flex;
  justify-content: space-between;
  padding: 14px 0;
  border-top: 1px solid #39424c;
  font-weight: 600;
}
dialog span {
  color: #ff785c;
}
@media (max-width: 760px) {
  .phone {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 60;
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    padding-bottom: env(safe-area-inset-bottom);
    background: #14191f;
    box-shadow: 0 -4px 22px #0002;
  }
  .phone a,
  .phone button {
    display: flex;
    flex-direction: column;
    gap: 5px;
    align-items: center;
    justify-content: center;
    min-height: 65px;
    color: #c2cbd7;
    font-size: 11px;
    font-weight: 650;
    border-top: 3px solid transparent;
  }
  .phone .router-link-exact-active {
    border-color: #ff5839;
    color: #ff846d;
    background: #ffffff08;
  }
}
</style>
