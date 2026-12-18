<script setup>
import { fighter } from './fighter.js'

useHead({
  title: fighter.name + ' | Fighter profile',
  htmlAttrs: { lang: 'en' }
})
</script>

<template>
  <main>
    <header>Fighter profile <span>Mock data</span></header>
    <h1>{{ fighter.name }}</h1>
    <p>{{ fighter.division }}</p>
    <h2>Professional MMA record</h2>
    <dl>
      <div><dt>Wins</dt><dd>{{ fighter.wins }}</dd></div>
      <div><dt>Losses</dt><dd>{{ fighter.losses }}</dd></div>
      <div><dt>Draws</dt><dd>{{ fighter.draws }}</dd></div>
      <div><dt>No contests</dt><dd>{{ fighter.noContests }}</dd></div>
    </dl>
    <small>Fictional athlete · Career totals across all promotions</small>
  </main>
</template>

<style>
body { margin: 0; background: #101215; color: #fafafa; font: 1rem system-ui; }
main { max-width: 48rem; margin: 10vh auto; padding: 5vw; }
header { display: flex; justify-content: space-between; border-top: 4px solid #ff6748; padding-top: 1rem; text-transform: uppercase; font-weight: 700; }
span, dd { color: #ff876d; }
h1 { font-size: clamp(3rem, 12vw, 7rem); letter-spacing: -.055em; margin: .6em 0 0; }
p { margin: 0 0 3rem; font-size: 1.25rem; }
h2 { font-size: 1rem; }
dl { display: grid; grid-template-columns: repeat(auto-fit, minmax(8rem, 1fr)); gap: .4rem; }
dl div { background: #20242a; padding: 1rem; }
dd { margin: 0; font-size: 2.5rem; font-weight: bold; }
small, p { color: #bcc5d0; }
</style>
