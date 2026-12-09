<script setup>
import { nextTick, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'
import { openCraterProfile } from './craterProfile'

// The preview is the center row of the 6 km by 4.8 km grid, sampled every 30 m.
const span = 4800
const spacing = 30
const initialNorth = 2400
const initialRange = [1426, 2471]
const north = ref(initialNorth)
const range = ref(initialRange)
const state = ref('preview')
const message = ref('')
const canvas = ref(null)
let request, scene

function close() {
  request?.abort()
  request = undefined
  scene?.dispose()
  scene = undefined
  state.value = 'preview'
  message.value = ''
  north.value = initialNorth
  range.value = initialRange
}

async function start() {
  const controller = new AbortController()
  request = controller
  state.value = 'loading'
  message.value = 'Loading VTK.wasm and the elevation grid…'
  try {
    await nextTick()
    if (controller.signal.aborted) return
    scene = await openCraterProfile(canvas.value, controller.signal)
    range.value = scene.setNorth(north.value)
    state.value = 'ready'
    message.value = ''
  } catch (error) {
    if (controller.signal.aborted) return
    console.warn('Could not start the elevation profile', error)
    close()
    message.value = 'The live chart could not load. The preview shows the central transect.'
  }
}

function move(meters) {
  if (!scene || meters === north.value) return
  range.value = scene.setNorth(meters)
  north.value = meters
}
function mapPosition(event) {
  if (state.value !== 'ready' || !event.isPrimary) return
  const map = event.currentTarget
  if (event.type === 'pointerdown' && event.button === 0) map.setPointerCapture(event.pointerId)
  if (!map.hasPointerCapture(event.pointerId)) return
  const bounds = map.getBoundingClientRect()
  const fraction = Math.max(0, Math.min(1, (bounds.bottom - event.clientY) / bounds.height))
  move(Math.round(fraction * span / spacing) * spacing)
}

onBeforeUnmount(close)
</script>

<template>
  <figure class="crater-profile">
    <div class="profile-views">
      <div class="profile-map" :class="{ active: state === 'ready' }"
        @pointerdown="mapPosition" @pointermove="mapPosition">
        <img :src="withBase('/capabilities/st-helens-relief.webp')" width="601" height="481"
          alt="North-up shaded relief of Mount St. Helens. A horizontal gold line marks the sampled row." draggable="false">
        <span class="map-north" aria-hidden="true">↑ N</span>
        <span class="transect" :style="{ bottom: (north / span * 100) + '%' }"></span>
      </div>
      <div class="profile-plot">
        <img v-if="state !== 'ready'" :src="withBase('/capabilities/st-helens-profile.webp')" width="1056" height="582"
          alt="The central elevation profile rises to the west crater wall, dips below 2,000 m, then climbs the east wall.">
        <canvas v-if="state !== 'preview'" ref="canvas" :class="{ ready: state === 'ready' }"
          :aria-label="'Elevation profile at ' + north + ' m north, ranging from ' + range[0] + ' to ' + range[1] + ' m.'"></canvas>
      </div>
    </div>
    <div class="profile-controls">
      <label v-if="state === 'ready'">
        <span>Distance from southern edge <strong>{{ (north / 1000).toFixed(2) }} km</strong></span>
        <input type="range" min="0" :max="span" :step="spacing" :value="north" aria-label="Distance from southern edge"
          :aria-valuetext="(north / 1000).toFixed(2) + ' kilometers north. Elevations from ' + range[0] + ' to ' + range[1] + ' meters.'"
          @input="move(Number($event.target.value))">
      </label>
      <span v-else>Distance from southern edge <strong>2.40 km</strong></span>
      <span>Elevation along line <strong>{{ range[0].toLocaleString('en-US') }}–{{ range[1].toLocaleString('en-US') }} m</strong></span>
      <button v-if="state === 'preview'" type="button" @click="start">Explore profile</button>
      <button v-else type="button" @click="close">{{ state === 'loading' ? 'Cancel' : 'Show preview' }}</button>
    </div>
    <p v-if="message" role="status">{{ message }}</p>
    <figcaption>Each profile runs 6 km from west to east. The axes keep the same scale as you move the line.</figcaption>
  </figure>
</template>

<style scoped>
.crater-profile { margin: 1.25rem 0; }
.profile-views { display: grid; grid-template-columns: 2fr 3fr; align-items: center; overflow: hidden; border-radius: 6px 6px 0 0; background: #101d25; }
.profile-map, .profile-plot { position: relative; min-width: 0; }
.profile-map { overflow: hidden; user-select: none; }
.profile-map.active { cursor: crosshair; touch-action: none; }
.profile-map img { display: block; width: 100%; height: auto; pointer-events: none; }
.map-north { position: absolute; top: .55rem; left: .6rem; padding: 0 .35rem; border-radius: 2px; background: #152329db; color: white; font-size: .8rem; font-weight: 650; }
.transect { position: absolute; left: 0; right: 0; height: 3px; background: #ffca63; box-shadow: 0 0 0 1px #322d22; transform: translateY(50%); pointer-events: none; }
.profile-plot { aspect-ratio: 20 / 11; }
.profile-plot img, .profile-plot canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
.profile-plot canvas { visibility: hidden; }
.profile-plot canvas.ready { visibility: visible; }
.profile-controls { display: flex; gap: .75rem 1.25rem; align-items: center; flex-wrap: wrap; padding: .9rem 1rem; border-radius: 0 0 6px 6px; background: var(--vp-c-bg-soft); font-size: .88rem; line-height: 1.45; }
.profile-controls strong { display: block; font-size: 1.08rem; font-variant-numeric: tabular-nums; }
.profile-controls label { flex: 1 1 13rem; }
.profile-controls label span { display: flex; align-items: baseline; flex-wrap: wrap; gap: .4rem; }
.profile-controls input { width: 100%; accent-color: var(--vp-c-brand-1); cursor: pointer; }
.profile-controls button { margin-left: auto; padding: .5rem .95rem; min-height: 42px; border: 1px solid var(--vp-c-brand-1); border-radius: 5px; color: var(--vp-c-brand-1); font-weight: 600; }
.profile-controls :is(input, button):focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 3px; }
.crater-profile figcaption, .crater-profile p { color: var(--vp-c-text-2); font-size: .9rem; margin: .5rem 0 0; }
@media (max-width: 640px) {
  .profile-views { grid-template-columns: 1fr; }
  .profile-map { width: min(100%, 25rem); justify-self: center; }
  .profile-controls { gap: .65rem; }
  .profile-controls label { flex-basis: 100%; }
}
</style>
