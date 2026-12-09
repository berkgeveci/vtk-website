<script setup>
import { nextTick, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'
import { loadEngine, showEngine } from './engineViewer'

const canvas = ref(null)
const state = ref('still')
const message = ref('')
let controller
let scene

async function open() {
  if (!navigator.gpu || !WebAssembly.Suspending) {
    message.value = 'This viewer requires a browser with WebGPU and WebAssembly JSPI.'
    return
  }

  const request = new AbortController()
  controller = request
  state.value = 'loading'
  message.value = 'Loading VTK.wasm and the engine meshes…'

  try {
    const engine = await loadEngine(request.signal)
    if (request.signal.aborted) return
    await nextTick()
    if (request.signal.aborted) return
    const nextScene = await showEngine(engine, canvas.value, request.signal)
    if (request.signal.aborted) {
      await nextScene.dispose()
      return
    }

    scene = nextScene
    state.value = 'ready'
    message.value = 'Drag to rotate. Scroll or pinch to zoom.'
  } catch (error) {
    if (request.signal.aborted) return
    console.warn('WebGPU engine viewer failed to load', error)
    state.value = 'still'
    message.value = 'The WebGPU viewer could not start. You can still view the original rendering.'
  }
}

function close() {
  controller?.abort()
  scene?.dispose().catch(error => console.warn('Could not close the WebGPU viewer', error))
  scene = undefined
  state.value = 'still'
  message.value = ''
}

function reset() {
  scene?.reset().catch(() => {
    message.value = 'The camera could not be reset.'
  })
}

onBeforeUnmount(close)
</script>

<template>
  <figure class="engine-example">
    <div class="engine-view">
      <img
        v-if="state !== 'ready'"
        :src="withBase('/whats-new/engine-webgpu.webp')"
        alt="A translucent violet engine cylinder head reveals pale green internal surfaces and channels."
        width="1024"
        height="820"
        loading="lazy"
      >
      <canvas
        v-if="state !== 'still'"
        ref="canvas"
        :class="{ 'is-ready': state === 'ready' }"
        aria-label="Interactive WebGPU rendering of the engine cylinder head"
        width="800"
        height="640"
      ></canvas>
    </div>
    <div class="engine-controls">
      <button v-if="state === 'still'" type="button" @click="open">Explore in 3D</button>
      <template v-else>
        <button v-if="state === 'ready'" type="button" @click="reset">Reset view</button>
        <button type="button" @click="close">{{ state === 'loading' ? 'Cancel' : 'Show original image' }}</button>
      </template>
      <span role="status">{{ message }}</span>
    </div>
    <figcaption>
      The CT scan contains 256 × 256 × 128 voxels (8 MiB raw). The interactive view downloads 1.9 MB of simplified surfaces and a 13.4 MB VTK.wasm runtime on first use.
      Scan courtesy of General Electric and volvis.org.
    </figcaption>
  </figure>
</template>

<style scoped>
.engine-example { margin-block: 1rem; }
.engine-view { position: relative; background: #0f151e; aspect-ratio: 5 / 4; overflow: hidden; border-radius: 6px; }
.engine-view img, .engine-view canvas { display: block; width: 100%; height: 100%; object-fit: contain; }
.engine-view canvas { position: absolute; inset: 0; visibility: hidden; touch-action: none; }
.engine-view canvas.is-ready { visibility: visible; }
.engine-controls { display: flex; align-items: center; flex-wrap: wrap; gap: .5rem .75rem; margin-top: .75rem; }
.engine-controls button { padding: .35rem .8rem; border: 1px solid var(--vp-c-divider); border-radius: 5px; color: var(--vp-c-brand-1); font-weight: 600; }
.engine-controls button:hover { border-color: var(--vp-c-brand-1); }
.engine-controls button:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.engine-example figcaption, .engine-controls span { color: var(--vp-c-text-2); font-size: .9rem; }
.engine-example figcaption { margin-top: .45rem; }
</style>
