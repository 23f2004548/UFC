<script setup>
import { Bookmark, ChevronRight } from "@lucide/vue";
import { record } from "./fighter";
import { useSeason } from "./store";
defineProps({ fighter: Object, compact: Boolean });
defineEmits(["save"]);
const store = useSeason();
</script>
<template>
  <div class="line">
    <RouterLink class="rowlink" :to="'/fighters/' + fighter.slug">
      <b class="position">{{ fighter.rank ?? "–" }}</b>
      <span class="monogram">{{
        fighter.name
          .split(" ")
          .map((s) => s[0])
          .join("")
      }}</span>
      <div class="flex-1">
        <strong>{{ fighter.name }}</strong
        ><small
          >{{ fighter.country
          }}<template v-if="fighter.nickname && !compact">
            · “{{ fighter.nickname }}”</template
          ></small
        >
      </div>
      <div class="optional" v-if="!compact">{{ fighter.division }}</div>
      <b>{{ record(fighter.career) }}</b>
      <span
        class="streak"
        :class="{ loss: fighter.career.streak.endsWith('L') }"
        >{{ fighter.career.streak }}</span
      >
      <ChevronRight v-if="compact" :size="16" />
    </RouterLink>
    <button
      v-if="!compact"
      :aria-label="'Save ' + fighter.name"
      :aria-pressed="store.saved(fighter.slug)"
      @click="$emit('save', fighter.slug)"
    >
      <Bookmark
        :size="18"
        :fill="store.saved(fighter.slug) ? 'currentColor' : 'none'"
      />
    </button>
  </div>
</template>
