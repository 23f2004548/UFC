<script setup>
import { ref, onUnmounted } from "vue";
const offer = ref();
function handle(e) {
  e.preventDefault();
  offer.value = e;
}
window.addEventListener("beforeinstallprompt", handle);
onUnmounted(() => window.removeEventListener("beforeinstallprompt", handle));
async function install() {
  await offer.value.prompt();
  offer.value = null;
}
</script>
<template>
  <button v-if="offer" class="more" @click="install">Install Roundbook</button>
</template>
