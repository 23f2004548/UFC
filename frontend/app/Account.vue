<script setup>
import Alerts from "./Alerts.vue";
import { ref } from "vue";
import { useSeason } from "./store";
import { api, score } from "./fighter";
const s = useSeason(),
  register = ref(false),
  username = ref(""),
  password = ref(""),
  busy = ref(false);
const reset = ref(false),
  code = ref(""),
  issued = ref(""),
  current = ref("");
async function issue() {
  busy.value = true;
  issued.value = "";
  try {
    issued.value = (
      await api("recovery", "POST", { password: current.value }, s.csrf)
    ).code;
  } catch (e) {
    s.notice = e.message;
  } finally {
    busy.value = false;
    current.value = "";
  }
}
async function submit() {
  busy.value = true;
  const action = reset.value ? "reset" : register.value ? "register" : "login";
  if (
    await s.change("auth/" + action, "POST", {
      username: username.value,
      password: password.value,
      code: code.value,
    })
  ) {
    password.value = "";
    code.value = "";
    issued.value = "";
    if (reset.value) {
      reset.value = false;
      s.notice = "Password updated. Sign in with your new password.";
    }
  }
  busy.value = false;
}
</script>
<template>
  <template v-if="s.user">
    <div class="heading">
      <h1>{{ s.user.username }}</h1>
      <a
        v-if="s.user.cloud"
        href="/signout-with-chatgpt?return_to=%2F"
        target="_top"
        >Sign out</a
      ><small v-else-if="s.user.local">Saved in this browser only</small
      ><button v-else class="btn dark" @click="s.change('auth/logout')">
        Sign out
      </button>
    </div>
    <div v-if="s.user.signIn" class="panel">
      <a
        class="btn"
        target="_top"
        href="/signin-with-chatgpt?return_to=%2F%23%2Faccount"
        >Sign in with ChatGPT</a
      >
      <p>
        Use Continue with Google on the sign-in page if that’s how you access
        ChatGPT. Guest favorites stay on this device.
      </p>
      <a
        class="more"
        href="https://help.openai.com/en/articles/4936828-resetting-or-changing-your-chatgpt-password"
        >Forgot your password? Account recovery ↗</a
      >
    </div>
    <p v-else-if="s.user.cloud">
      Favorites sync across devices.
      <RouterLink v-if="s.user.admin" class="more" to="/admin"
        >Open admin dashboard →</RouterLink
      >
    </p>
    <details v-else-if="!s.user.local" class="panel">
      <summary>Set up password recovery</summary>
      <form @submit.prevent="issue">
        <label
          >Current password<input
            type="password"
            v-model="current"
            required
            autocomplete="current-password"
        /></label>
        <button class="btn" :disabled="busy">Create recovery code</button>
        <div v-if="issued">
          <p>
            Store this code privately. It expires after 90 days. Resetting the
            password invalidates all codes and existing sessions.
          </p>
          <textarea
            aria-label="Single-use recovery code"
            readonly
            :value="issued"
            style="width: 100%"
          ></textarea
          ><button type="button" @click="issued = ''">Hide code</button>
        </div>
      </form>
    </details>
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
    <h2>
      {{ reset ? "Reset password" : register ? "Create account" : "Sign in" }}
    </h2>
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
      >{{ reset ? "New password" : "Password"
      }}<input
        required
        v-model="password"
        type="password"
        minlength="12"
        maxlength="128"
        :autocomplete="register || reset ? 'new-password' : 'current-password'"
    /></label>
    <label v-if="reset"
      >Recovery code<input
        v-model.trim="code"
        required
        autocomplete="off"
        maxlength="512"
    /></label>
    <small>Use 12–128 characters.</small>
    <button type="submit" class="btn w-full" :disabled="busy">
      {{ reset ? "Reset password" : register ? "Create account" : "Sign in" }}
    </button>
    <button
      v-if="!reset"
      class="more"
      type="button"
      @click="
        register = !register;
        s.notice = '';
      "
    >
      {{ register ? "Already registered? Sign in" : "Create an account" }}
    </button>
    <button
      type="button"
      class="more"
      v-if="!register"
      @click="
        reset = !reset;
        code = '';
        password = '';
        s.notice = '';
      "
    >
      {{ reset ? "Back to sign in" : "Forgot password? Use recovery code" }}
    </button>
  </form>
</template>
