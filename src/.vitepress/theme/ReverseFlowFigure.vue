<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'

// Areas in mm² computed by public/examples/reverse-flow-area.py on the bundled section.
const cuts = [
  { speed: 0, area: 54.6 },
  { speed: 5, area: 20.4 },
  { speed: 10, area: 12.0 },
  { speed: 15, area: 5.6 },
]
const speed = ref(0)
const cut = computed(() => cuts.find(item => item.speed === speed.value)!)
</script>

<template>
  <figure class="flow-figure">
    <img :src="withBase('/capabilities/reverse-flow-' + speed + '.webp')" width="1360" height="410"
      :alt="'Center section ahead of the fin. Orange marks the region of reverse flow at the selected cutoff, covering ' + cut.area.toFixed(1) + ' square millimeters.'">
    <div class="flow-controls">
      <fieldset>
        <legend>Minimum upstream speed (mm/s)</legend>
        <label v-for="item in cuts" :key="item.speed">
          <input v-model="speed" type="radio" name="reverse-speed" :value="item.speed">
          <span>{{ item.speed }}</span>
        </label>
      </fieldset>
      <div class="flow-result" role="status">Selected area <strong>{{ cut.area.toFixed(1) }} mm²</strong></div>
    </div>
    <figcaption>Water approaches the fin from the left. Pale streamlines curl just above the plate. Orange marks the part of the section moving upstream at the selected speed or faster.</figcaption>
  </figure>
</template>

<style scoped>
.flow-figure { margin: 1.25rem 0; }
.flow-figure img { width: 100%; height: auto; border-radius: 6px 6px 0 0; }
.flow-controls {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem;
  background: var(--vp-c-bg-soft); border-radius: 0 0 6px 6px; padding: 1rem 1.25rem;
}
.flow-controls fieldset { border: 0; margin: 0; padding: 0; min-width: 0; }
.flow-controls legend, .flow-result { font-size: .9rem; line-height: 1.5; }
.flow-controls legend { margin-bottom: .35rem; }
.flow-controls label { display: inline-block; position: relative; margin-right: .35rem; cursor: pointer; }
.flow-controls input { position: absolute; opacity: 0; }
.flow-controls label span {
  display: grid; place-items: center; min-width: 2.75rem; min-height: 2.75rem;
  border: 1px solid var(--vp-c-divider); border-radius: 4px; background: var(--vp-c-bg);
}
.flow-controls input:checked + span { background: var(--vp-c-text-1); color: var(--vp-c-bg); font-weight: 700; }
.flow-controls input:focus-visible + span { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.flow-result strong { display: block; font-size: 1.5rem; line-height: 1.3; font-variant-numeric: tabular-nums; }
.flow-figure figcaption { margin-top: .5rem; color: var(--vp-c-text-2); font-size: .9rem; line-height: 1.5; }
</style>
