<script setup>
import Alerts from "./Alerts.vue";
import { ref } from "vue";
import { useSeason } from "./store";
import { score } from "./fighter";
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
      <a
        v-if="s.user.cloud"
        target="_top"
        href="/signout-with-chatgpt?return_to=%2F"
        >Sign out</a
      ><small v-else-if="s.user.local">Saved in this browser only</small
      ><button v-else class="btn dark" @click="s.change('auth/logout')">
        Sign out
      </button>
    </div>
    <p v-if="s.user.signIn">
      <a
        class="btn"
        target="_top"
        href="/signin-with-chatgpt?return_to=%2F%23%2Faccount"
        >Sign in with ChatGPT</a
      >
      Save fighters across devices. Guest saves stay on this browser.
    </p>
    <p v-if="s.user.cloud">Your favorites sync across devices.</p>
    <Alerts :key="s.user.username" />
    <h2>Saved fighters</h2>
    <div class="panel">
      <div class="cardline" v-for="id in s.user.favorites" :key="id">
        <RouterLink :to="'/history/fighters/' + id"
          ><Portrait :id="id" :size="48" /><b>{{ s.people[id]?.name }}</b
          ><small v-if="s.people[id]">{{
            score(s.people[id])
          }}</small></RouterLink
        >
        <button @click="s.toggle(id)">Remove</button>
      </div>
      <p v-if="!s.user.favorites.length">
        Save a fighter from their profile to see them here.
      </p>
      <RouterLink to="/history/fighters" class="more"
        >Browse fighters →</RouterLink
      >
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
