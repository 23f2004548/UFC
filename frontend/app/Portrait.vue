<script setup>
import { computed } from "vue";
import portraits from "./portraits.json";
import { useSeason } from "./store";
const props = defineProps({
  id: { type: String, required: true },
  size: { type: Number, default: 36 },
});
const store = useSeason();
// Local licensed additions take priority without probing the network for missing files.
const overrides = import.meta.glob("./headshots/*.webp", {
  eager: true,
  import: "default",
});
const photo = computed(() => {
  if (store.hidden.includes(props.id)) return null;
  const extra = store.edits["photo:" + props.id];
  if (extra) return { url: extra.value };
  const file = overrides["./headshots/" + props.id + ".webp"];
  return file ? { url: file } : portraits[props.id];
});
const initials = computed(() => {
  const words = (store.people[props.id]?.name || props.id.replaceAll("-", " "))
    .split(" (")[0]
    .split(" ");
  return (
    words[0][0] + (words.length > 1 ? words.at(-1)[0] : "")
  ).toUpperCase();
});
const hue = computed(
  () =>
    [206, 165, 232, 354, 21, 270, 196][
      Array.from(props.id).reduce(
        (n, ch) => (n * 31 + ch.charCodeAt(0)) % 997,
        0,
      ) % 7
    ],
);
</script>
<template>
  <span
    class="pfp"
    aria-hidden="true"
    :data-fighter="id"
    :style="{ '--size': size + 'px', '--hue': hue }"
  >
    <span class="initials">{{ initials }}</span>
    <img
      v-if="photo"
      :key="id"
      :class="{ sheet: photo.sheet != null }"
      :src="photo.url || '/portraits/' + photo.sheet + '.webp'"
      alt=""
      :loading="photo.sheet != null ? 'eager' : 'lazy'"
      decoding="async"
      referrerpolicy="no-referrer"
      :style="
        photo.sheet != null
          ? {
              left: -(photo.slot % 8) * 100 + '%',
              top: -Math.floor(photo.slot / 8) * 100 + '%',
            }
          : {}
      "
      @error="$event.target.hidden = true"
    />
  </span>
</template>
<style scoped>
.pfp {
  position: relative;
  display: inline-flex;
  isolation: isolate;
  overflow: hidden;
  border-radius: 50%;
  vertical-align: middle;
  align-items: center;
  justify-content: center;
  flex: none;
  width: var(--diameter, var(--size));
  height: var(--diameter, var(--size));
  background: linear-gradient(
    145deg,
    hsl(var(--hue) 42% 40%),
    hsl(var(--hue) 40% 16%)
  );
  box-shadow: 0 0 0 1px #85929d42;
  margin-right: var(--gap, 9px);
  text-align: center;
}
.initials {
  font: 700 calc(var(--diameter, var(--size)) * 0.43)/1 var(--display);
  color: #fff;
  letter-spacing: 0.01em;
}
.pfp img {
  position: absolute;
  display: block;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 50% 20%;
  pointer-events: none;
}
.pfp img.sheet {
  width: 800%;
  height: 800%;
  max-width: none;
}
.pfp img[hidden] {
  display: none;
}
</style>
