<script setup>
import { ref } from "vue";
import { useSeason } from "./store";
import FighterRow from "./FighterRow.vue";
const s = useSeason(),
  register = ref(false),
  username = ref(""),
  password = ref(""),
  busy = ref(false);
async function submit() {
  busy.value = true;
  if (
    await s.change("auth/" + (register.value ? "register" : "login"), "POST", {
      username: username.value,
      password: password.value,
    })
  )
    password.value = "";
  busy.value = false;
}
</script>
<template>
  <template v-if="s.user">
    <div class="heading">
      <h1>{{ s.user.username }}</h1>
      <button class="btn dark" @click="s.change('auth/logout')">
        Sign out
      </button>
    </div>
    <h2>Saved fighters</h2>
    <div class="panel">
      <FighterRow
        v-for="f in s.rows.filter((f) => s.saved(f.slug))"
        :key="f.slug"
        :fighter="f"
        @save="s.toggle"
      />
      <p v-if="!s.user.favorites.length">
        Save a fighter from the rankings to see them here.
      </p>
      <RouterLink to="/rankings" class="more">Browse rankings →</RouterLink>
    </div></template
  >
  <form v-else @submit.prevent="submit" class="panel login">
    <h2>{{ register ? "Create account" : "Sign in" }}</h2>
    <p>Keep your favorite fighters together.</p>
    <label
      >Username<input
        required
        v-model="username"
        autocomplete="username"
        pattern="[A-Za-z0-9_]{3,32}"
        title="3–32 letters, numbers or underscores"
    /></label>
    <label
      >Password<input
        required
        v-model="password"
        type="password"
        minlength="12"
        maxlength="128"
        :autocomplete="register ? 'new-password' : 'current-password'"
    /></label>
    <small>Use 12–128 characters.</small>
    <button type="submit" class="btn w-full" :disabled="busy">
      {{ register ? "Create account" : "Sign in" }}
    </button>
    <button
      class="more"
      type="button"
      @click="
        register = !register;
        s.notice = '';
      "
    >
      {{ register ? "Already registered? Sign in" : "Create an account" }}
    </button>
  </form>
</template>
