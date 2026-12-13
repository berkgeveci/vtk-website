<script setup>
import { nextTick, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'

const props = defineProps({ kind: { type: String, required: true }, image: String, alt: String })
const canvasNames = {
  spring: 'Rotatable spring with a polygonal tube cross-section',
  beam: 'Interactive cantilever beam deformation', stress: 'Interactive stress tensor slice',
  tissue: 'Rotatable CT scan with a movable tissue lens', lorenz: 'Rotatable Lorenz visit-count surface'
}
const state = ref('still'), message = ref(''), result = ref(''), canvas = ref(null)
const mode = ref('mode1'), scale = ref(1.5), slice = ref(3)
const position = ref(0), visits = ref(2), showPath = ref(false)
const sides = ref(3)
let request, scene
const settings = () => ({ mode: mode.value, scale: scale.value, slice: slice.value,
  position: position.value, visits: visits.value, showPath: showPath.value, sides: sides.value })

function close() {
  request?.abort()
  scene?.dispose()
  scene = undefined
  state.value = 'still'
  message.value = ''
  result.value = ''
}

function failed(error) {
  console.warn('VTK.wasm lesson viewer', error)
  close()
  message.value = 'The interactive view could not run. Check your connection and WebGL 2 support, or run the Python example below.'
}

async function open() {
  const current = new AbortController()
  request = current
  state.value = 'loading'
  message.value = 'Loading VTK.wasm…'
  try {
    await nextTick()
    const { openLearnScene } = await import('./learnWasmViewer')
    if (current.signal.aborted) return
    const loaded = await openLearnScene(props.kind, canvas.value, settings(), current.signal)
    if (current.signal.aborted) { loaded.dispose(); return }
    scene = loaded
    result.value = scene.result
    state.value = 'ready'
    message.value = 'Drag to rotate. Scroll or pinch to zoom.'
  } catch (error) {
    if (!current.signal.aborted) failed(error)
  }
}

function update() {
  try { result.value = scene.update(settings()) } catch (error) { failed(error) }
}
onBeforeUnmount(close)
</script>

<template>
  <figure class="learn-wasm">
    <div class="surface">
      <img v-if="state !== 'ready'" :src="withBase(image)" :alt="alt" width="1200" height="780">
      <canvas v-if="state !== 'still'" ref="canvas" :class="{ visible: state === 'ready' }"
        :aria-label="canvasNames[kind]" @contextmenu.prevent />
    </div>
    <div v-if="state === 'ready'" class="settings">
      <label v-if="kind === 'spring'" class="range-field">Cross-section sides <span aria-hidden="true">{{ sides }}</span>
        <input v-model.number="sides" type="range" min="3" max="24" @input="update">
      </label>
      <template v-else-if="kind === 'beam'">
        <label>Vibration mode
          <select v-model="mode" @change="update">
            <option value="mode1">Mode 1 · bend</option><option value="mode3">Mode 3 · twist</option>
          </select>
        </label>
        <label class="range-field">Displacement scale <span aria-hidden="true">{{ scale }}</span>
          <input v-model.number="scale" type="range" min="-2" max="2" step="0.1" @input="update">
        </label>
      </template>
      <label v-else-if="kind === 'stress'" class="range-field">Slice <span aria-hidden="true">{{ slice }}</span>
        <input v-model.number="slice" type="range" min="0" max="7" step="1" @input="update">
      </label>
      <label v-else-if="kind === 'tissue'" class="range-field">Lens position <span aria-hidden="true">{{ position }}%</span>
        <input v-model.number="position" type="range" min="0" max="100" step="1" :aria-valuetext="position + '%'" @change="update">
      </label>
      <template v-else>
        <label class="range-field">Minimum visits <span aria-hidden="true">{{ visits }}</span>
          <input v-model.number="visits" type="range" min="1" max="20" @input="update">
        </label>
        <label class="toggle"><input v-model="showPath" type="checkbox" @change="update"> Overlay trajectory</label>
      </template>
    </div>
    <div class="actions">
      <button v-if="state === 'still'" @click="open">Explore in 3D</button>
      <button v-if="state === 'ready'" @click="scene.resetCamera()">Reset camera</button>
      <button v-if="state !== 'still'" @click="close">{{ state === 'loading' ? 'Cancel' : 'Show figure' }}</button>
    </div>
    <output v-if="result" class="metrics">{{ result }}</output>
    <span role="status">{{ message }}</span>
  </figure>
</template>

<style scoped src="./learnWasm.css"></style>
