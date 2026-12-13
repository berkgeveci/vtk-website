<script setup>
import { nextTick, onBeforeUnmount, reactive, ref } from 'vue'
import { withBase } from 'vitepress'

const props = defineProps({ kind: String, image: String, alt: String })
const state = ref('still'), canvas = ref(null), message = ref(''), result = ref({})
const settings = reactive({ mpg: 30, weight: 2500, period: 16, notch: 64 })
let request, chart, observer

function close() {
  request?.abort()
  observer?.disconnect()
  chart?.dispose()
  chart = undefined
  result.value = {}
  message.value = ''
  state.value = 'still'
}

function failed(error) {
  console.warn('VTK.wasm lesson chart', error)
  close()
  message.value = 'The chart could not load. Retry or run the Python example below.'
}

async function open() {
  const current = new AbortController()
  request = current
  state.value = 'loading'
  message.value = 'Loading WebAssembly and the data…'
  try {
    await nextTick()
    const { openSpectrum, openCars } = await import('./learnCharts')
    current.signal.throwIfAborted()
    const loaded = await (props.kind === 'cars' ? openCars : openSpectrum)(canvas.value, current.signal)
    if (current.signal.aborted) { loaded.dispose(); return }
    chart = loaded
    result.value = chart.update(settings)
    state.value = 'ready'
    message.value = ''
    observer = new ResizeObserver(() => chart?.draw())
    observer.observe(canvas.value)
  } catch (error) { if (!current.signal.aborted) failed(error) }
}

function update() {
  try { result.value = chart.update(settings) } catch (error) { failed(error) }
}
onBeforeUnmount(close)
</script>

<template>
  <figure class="learn-wasm">
    <div class="surface">
      <img v-if="state !== 'ready'" :src="withBase(image)" :alt="alt" width="1200" height="780">
      <canvas v-if="state !== 'still'" ref="canvas" :class="{ visible: state === 'ready' }" :aria-label="kind === 'cars' ? 'Car records on four parallel axes' : 'Filtered masonry image and horizontal frequency spectrum'" />
    </div>
    <div v-if="state === 'ready'" class="settings">
      <template v-if="kind === 'cars'">
        <label class="range-field">Minimum economy <span aria-hidden="true">{{ settings.mpg }} mpg</span>
          <input v-model.number="settings.mpg" type="range" min="9" max="47" step="1"
            :aria-valuetext="settings.mpg + ' miles per gallon'" @input="update">
        </label>
        <label class="range-field">Maximum weight <span aria-hidden="true">{{ settings.weight }} lb</span>
          <input v-model.number="settings.weight" type="range" min="1500" max="5200" step="50"
            :aria-valuetext="settings.weight + ' pounds'" @input="update">
        </label>
      </template>
      <template v-else>
        <label>Stripe period
          <select v-model.number="settings.period" @change="update">
            <option v-for="p in [8, 16, 32]" :key="p" :value="p">{{ p }} pixels</option>
          </select>
        </label>
        <label>Remove frequency pair
          <select v-model.number="settings.notch" @change="update">
            <option :value="0">Off</option>
            <option v-for="k in [32, 64, 128]" :key="k" :value="k">±{{ k }} cycles</option>
          </select>
        </label>
      </template>
    </div>
    <div class="actions">
      <button v-if="state === 'still'" @click="open">{{ kind === 'cars' ? 'Brush the records' : 'Filter the image' }}</button>
      <button v-if="state !== 'still'" @click="close">{{ state === 'loading' ? 'Cancel' : 'Show figure' }}</button>
    </div>
    <output v-if="result.text" :class="{ metrics: kind === 'spectrum' }">{{ result.text }}</output>
    <span role="status">{{ message }}</span>
    <details v-if="result.names?.length">
      <summary>Matching cars ({{ result.names.length }})</summary>
      <ul tabindex="0" aria-label="Matching car names"><li v-for="(name, i) in result.names" :key="i">{{ name }}</li></ul>
    </details>
  </figure>
</template>

<style scoped src="./learnWasm.css"></style>
<style scoped>
details ul { max-height: 12rem; overflow: auto; }
</style>
