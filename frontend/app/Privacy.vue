<script setup>
import { ref } from "vue";
const disabled = ref(false);
try {
  disabled.value = localStorage.roundbookMetrics === "off";
} catch {}
function change() {
  try {
    localStorage.roundbookMetrics = disabled.value ? "on" : "off";
    disabled.value = !disabled.value;
  } catch {}
}
</script>
<template>
  <section class="panel p-5">
    <h1>Privacy &amp; data</h1>
    <p>
      Effective 20 December 2026 · Roundbook is an independent sports archive.
    </p>
    <h2>On your device</h2>
    <p>
      Guest favorites, theme, alert preferences and read status use browser
      storage. Clearing site data removes local settings. Archive questions run
      locally and disappear when you leave the lab.
    </p>
    <h2>Online account</h2>
    <p>
      The hosted edition gets your sign-in identity from ChatGPT. Email is used
      to check administrator access. Favorites and free league picks use an
      account identifier. Public totals omit account identifiers. Changing a
      pick replaces it before the deadline. Saved picks persist for scoring.
      Daily recovery copies rotate after seven days of daily activity. For
      account data requests, contact the site operator privately. Never post
      personal information on GitHub.
    </p>
    <h2>Traffic and diagnostics</h2>
    <p>
      The hosted app counts page views and browser errors by day for up to 30
      days of daily activity. These counters receive no query, error text or
      account ID in the request body. The hosting provider processes network
      requests. Do Not Track and Global Privacy Control disable these counters.
    </p>
    <button class="btn" @click="change">
      {{ disabled ? "Allow aggregate counters" : "Disable aggregate counters" }}
    </button>
    <h2>External content</h2>
    <p>
      GitHub supplies archive updates and Wikimedia supplies some portraits.
      These services receive network information when content loads. Photo
      rights remain with their owners.
    </p>
    <RouterLink class="more" to="/credits"
      >Image credits and licenses →</RouterLink
    >
  </section>
</template>
<style scoped>
p {
  margin: 12px 0 24px;
}
</style>
