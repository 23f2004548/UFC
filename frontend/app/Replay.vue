<script setup>
import { io } from "socket.io-client";
import { onUnmounted, ref } from "vue";
import { useSeason } from "./store";
const s = useSeason(),
  status = ref("Connecting"),
  frame = ref(null),
  paused = ref(false);
let latest = null;
const socket = io({ transports: ["websocket"] });
socket.on("connect", () => {
  status.value = "Connected";
  socket.emit("watch");
});
socket.on("disconnect", () => (status.value = "Disconnected · reconnecting"));
socket.on("connect_error", () => (status.value = "Waiting for replay server"));
socket.on("frame", (data) => {
  if (latest && data.tick < latest.tick) return;
  latest = data;
  if (!paused.value) frame.value = data;
});
function toggle() {
  paused.value = !paused.value;
  if (!paused.value) frame.value = latest;
}
onUnmounted(() => socket.disconnect());
</script>
<template>
  <h1>Simulated replay</h1>
  <p>
    Fictional commentary · Repeats automatically every few seconds. No live
    results.
  </p>
  <div class="panel">
    <div class="heading">
      <h2>
        {{
          s.events.find((e) => e.slug === frame?.event)?.title || "Commentary"
        }}
      </h2>
      <button class="btn dark" @click="toggle">
        {{ paused ? "Resume at current moment" : "Pause" }}
      </button>
    </div>
    <div class="caption">{{ status }} {{ paused ? "· Paused" : "" }}</div>
    <ol aria-live="polite">
      <li v-for="(line, i) in frame?.lines" :key="i" class="result">
        {{ line }}
      </li>
    </ol>
    <RouterLink v-if="frame?.event" class="more" :to="'/events/' + frame.event"
      >Full results →</RouterLink
    >
  </div>
</template>
