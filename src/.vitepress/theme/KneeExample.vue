<script setup>
import { nextTick, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'
import { loadKnee, showKnee } from './kneeViewer'

const volume = ref(null)
const slice = ref(null)
const state = ref('still')
const message = ref('')
const sample = ref(0)
const first = ref(0)
const last = ref(0)
const cutaway = ref(true)
let request
let scene
let frame

async function open() {
  const controller = new AbortController()
  request = controller
  state.value = 'loading'
  message.value = 'Loading the scan and VTK.wasm…'

  try {
    const data = await loadKnee(controller.signal)
    await nextTick()
    if (controller.signal.aborted) return
    scene = showKnee(data, volume.value, slice.value)
    first.value = scene.first
    last.value = scene.last
    sample.value = scene.initial
    state.value = 'ready'
    message.value = 'Drag the 3D view to rotate.'
  } catch (error) {
    if (controller.signal.aborted) return
    console.warn('Knee viewer failed to load', error)
    state.value = 'still'
    message.value = 'The interactive scan could not start. You can still see the preview.'
  }
}

function close() {
  request?.abort()
  cancelAnimationFrame(frame)
  try {
    scene?.dispose()
  } catch (error) {
    console.warn('Could not close the knee viewer', error)
  }
  scene = undefined
  cutaway.value = true
  state.value = 'still'
  message.value = ''
}

function updateSlice() {
  cancelAnimationFrame(frame)
  frame = requestAnimationFrame(() => {
    try {
      scene?.setSlice(sample.value, cutaway.value)
    } catch (error) {
      console.warn('Could not update the knee slice', error)
      message.value = 'The scan could not be updated.'
    }
  })
}

function reset() {
  scene?.resetView()
}

onBeforeUnmount(close)
</script>

<template>
  <figure class="knee-example">
    <div class="knee-views">
      <div class="knee-panel">
        <div class="knee-image">
          <img
            v-if="state !== 'ready'"
            :src="withBase('/whats-new/knee-cutaway.webp')"
            alt="An oblique cutaway of the knee, with dense bone in ivory and surrounding tissue partly transparent."
            width="608"
            height="528"
            loading="lazy"
          >
          <canvas
            v-if="state !== 'still'"
            ref="volume"
            :class="{ 'is-ready': state === 'ready' }"
            width="608"
            height="528"
            aria-label="Interactive 3D volume rendering of the knee"
            @contextmenu.prevent
          ></canvas>
        </div>
        <span class="knee-label">3D {{ cutaway ? 'cutaway' : 'volume' }}</span>
      </div>
      <div class="knee-panel">
        <div class="knee-image">
          <img
            v-if="state !== 'ready'"
            :src="withBase('/whats-new/knee-slice.webp')"
            alt="A matching grayscale scan slice through the knee joint."
            width="440"
            height="528"
            loading="lazy"
          >
          <canvas
            v-if="state !== 'still'"
            ref="slice"
            :class="{ 'is-ready': state === 'ready' }"
            width="440"
            height="528"
            aria-label="Grayscale scan slice at the selected position"
          ></canvas>
        </div>
        <span class="knee-label">Matching scan slice</span>
      </div>
    </div>
    <div v-if="state === 'ready'" class="knee-settings">
      <label class="knee-scrubber">
        <span>Slice position</span>
        <input
          v-model.number="sample"
          type="range"
          :min="first"
          :max="last"
          :aria-valuetext="`Slice ${sample - first + 1} of ${last - first + 1}`"
          @input="updateSlice"
        >
        <output aria-hidden="true">{{ sample - first + 1 }} / {{ last - first + 1 }}</output>
      </label>
      <label class="knee-toggle">
        <input v-model="cutaway" type="checkbox" @change="updateSlice">
        Clip the 3D view
      </label>
    </div>
    <div class="knee-actions">
      <button v-if="state === 'still'" type="button" class="knee-open" @click="open">Explore the scan</button>
      <template v-else>
        <button v-if="state === 'ready'" type="button" @click="reset">Reset camera</button>
        <button type="button" @click="close">{{ state === 'loading' ? 'Cancel' : 'Show preview' }}</button>
      </template>
      <span role="status">{{ message }}</span>
    </div>
    <figcaption>Visible Woman knee volume with 104 browser slices at their original in-plane resolution.</figcaption>
  </figure>
</template>

<style scoped>
.knee-example { margin-block: 1rem; }
.knee-views { display: grid; grid-template-columns: 608fr 440fr; gap: 2px; overflow: hidden; border-radius: 6px; background: #253345; }
.knee-panel { min-width: 0; background: #0b121b; }
.knee-image { position: relative; aspect-ratio: 608 / 528; }
.knee-panel + .knee-panel .knee-image { aspect-ratio: 440 / 528; }
.knee-image img, .knee-image canvas { display: block; width: 100%; height: 100%; object-fit: contain; }
.knee-image canvas { position: absolute; inset: 0; visibility: hidden; touch-action: none; }
.knee-image canvas.is-ready { visibility: visible; }
.knee-label { display: block; padding: .35rem .65rem; color: #e1e8ef; font-size: .8rem; }
.knee-settings, .knee-actions { display: flex; align-items: center; gap: .6rem .85rem; flex-wrap: wrap; margin-top: .75rem; }
.knee-scrubber { display: flex; flex: 1 1 16rem; align-items: center; gap: .65rem; font-size: .9rem; }
.knee-scrubber input { flex: 1; min-width: 3rem; }
.knee-scrubber output { min-width: 4.75em; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.knee-toggle { display: flex; align-items: center; gap: .4rem; font-size: .9rem; }
.knee-settings input { accent-color: var(--vp-c-brand-1); }
.knee-actions button { padding: .35rem .8rem; border: 1px solid var(--vp-c-divider); border-radius: 5px; color: var(--vp-c-brand-1); font-weight: 600; }
.knee-actions button:hover { border-color: var(--vp-c-brand-1); }
.knee-actions button.knee-open { border-color: var(--vp-button-brand-border); background: var(--vp-button-brand-bg); color: var(--vp-button-brand-text); }
.knee-actions button.knee-open:hover { background: var(--vp-button-brand-hover-bg); }
.knee-actions button:focus-visible, .knee-settings input:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.knee-example figcaption, .knee-actions span { color: var(--vp-c-text-2); font-size: .9rem; }
.knee-example figcaption { margin-top: .45rem; }
@media (max-width: 540px) {
  .knee-views { grid-template-columns: minmax(0, 1fr); }
  .knee-panel + .knee-panel .knee-image { aspect-ratio: 608 / 528; }
}
</style>
