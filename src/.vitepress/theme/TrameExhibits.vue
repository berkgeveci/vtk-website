<script setup>
import { withBase } from 'vitepress'

const exhibits = [
  { key: 'turbine', label: 'Turbine', title: 'Where does blade pressure fall?', text: 'Pick a node on the Aachen turbine’s first stator to find its pressure on the plot. Brush the plot to see where the selected nodes lie on the blade. The download includes a Jupyter notebook for working with the same selection in Python.' },
  { key: 'vessel', label: 'Vessel mesh', title: 'Which details survive simplification?', text: 'Compare the original blood-vessel wall with a reduced mesh under a shared camera. The error view measures the distance from each original vertex to the simplified surface and highlights the largest deviations.' },
  { key: 'pulses', label: 'Tracer pulses', title: 'Why do identical releases separate?', text: 'Follow two pulses released one second apart in an analytic, time-varying flow. Scrub time, then overlay gray streamlines to compare instantaneous flow direction with the paths the tracers actually followed.' },
  { key: 'ct', label: 'CT slices', title: 'Where is this voxel in the skull?', text: 'Pick a location in an axial head CT slice. Follow the amber marker and slice plane in 3D as you scroll through the scan, change the bone isovalue, or switch to volume rendering.' },
  { key: 'shading', label: 'Shading', title: 'How smooth is the mesh?', text: 'Rotate the cow and predict where its largest triangles are. Switch from smooth to flat shading, reveal the edges, and turn the light off to see which cues come from geometry and which come from lighting.' },
]
// A static deployment can supply a live URL for each hosted Python process.
const live = JSON.parse(import.meta.env.VITE_TRAME_EXHIBIT_URLS || '{}')
const asset = (key, extension) => withBase(`/gallery/trame/${key}.${extension}`)
</script>

<template>
  <div class="exhibits">
    <nav aria-label="Jump to an exhibit">
      <a v-for="ex in exhibits" :key="ex.key" :href="'#' + ex.key">{{ ex.label }}</a>
    </nav>
    <article v-for="ex in exhibits" :key="ex.key" :aria-labelledby="ex.key">
      <h3 :id="ex.key">{{ ex.title }}</h3>
      <video :aria-label="ex.title" :poster="asset(ex.key, 'jpg')" :src="asset(ex.key, 'mp4')"
        controls playsinline preload="none"></video>
      <p>{{ ex.text }}</p>
      <div class="actions">
        <a :href="asset(ex.key, 'zip')" download :aria-label="`Download the ${ex.label} example (ZIP)`">Download example (ZIP)</a>
        <a :href="asset(ex.key, 'mp4')" download :aria-label="`Download the ${ex.label} recording (MP4)`">Save video (MP4)</a>
        <a v-if="live[ex.key]" :href="live[ex.key]" target="_blank" rel="noopener">Open live exhibit ↗</a>
      </div>
    </article>
  </div>
</template>

<style scoped>
.exhibits nav, .actions { display:flex; flex-wrap:wrap; align-items:center; gap:.45rem 1rem }
.exhibits nav { margin-block:1rem 2rem }
.exhibits article { margin-bottom:2.25rem }
.exhibits h3 { margin-bottom:.85rem; scroll-margin-top:6rem }
.exhibits video { width:100%; display:block; aspect-ratio:3/2; border-radius:10px; background:#102b32 }
.exhibits p { margin-block:.75rem }
.actions { font-size:.9rem }
.actions a:first-child { padding:.25rem .75rem; border-radius:6px; background:#18584e; color:white; text-decoration:none }
</style>
