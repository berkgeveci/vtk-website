<script setup>
import { computed, nextTick, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'
import { loadWidgetExample, showWidgetExample } from './widgetViewer'

const examples = {
  plane: {
    label: 'Slicing plane',
    instructions: 'Drag the cyan plane to move the slice. Drag a gold arrow to tilt it.',
    image: '/capabilities/slicing-plane.webp',
    alt: 'A cyan slicing plane and gold tilt handles over the grayscale knee scan.'
  },
  box: {
    label: 'Clipping box',
    instructions: 'Drag a face handle to crop the casting. Shift-drag a handle to move the whole box.',
    image: '/capabilities/clipping-box.webp',
    alt: 'A cyan box with gold face handles crops the blue engine casting and its gold passages.'
  }
}

const kind = ref('plane')
const example = computed(() => examples[kind.value])
const state = ref('preview')
const message = ref('')
const canvas = ref(null)
let request
let scene

function close() {
  request?.abort()
  request = undefined
  try {
    scene?.dispose()
  } catch (error) {
    console.warn('Could not close the 3D widget', error)
  }
  scene = undefined
  state.value = 'preview'
  message.value = ''
}

async function open() {
  const controller = new AbortController()
  request = controller
  state.value = 'loading'
  message.value = 'Loading VTK.wasm and the data…'

  try {
    const data = await loadWidgetExample(kind.value, controller.signal)
    await nextTick()
    if (controller.signal.aborted) return
    scene = showWidgetExample(data, canvas.value)
    state.value = 'ready'
    message.value = 'Drag outside the widget to orbit. Scroll to zoom.'
  } catch (error) {
    if (controller.signal.aborted) return
    console.warn('Could not start the 3D widget', error)
    state.value = 'preview'
    message.value = 'The interactive view could not start. This example needs WebGL 2.'
  }
}

function select(next) {
  if (next === kind.value) return
  const reopen = state.value !== 'preview'
  close()
  kind.value = next
  if (reopen) open()
}

onBeforeUnmount(close)
</script>

<template>
  <figure class="widget-examples">
    <div class="widget-controls">
      <div class="widget-toolbar" role="group" aria-label="Choose a 3D widget">
        <button v-for="(item, key) in examples" :key="key" type="button"
          :aria-pressed="key === kind" @click="select(key)">
          {{ item.label }}
        </button>
      </div>
      <div class="widget-toolbar">
        <button v-if="state === 'preview'" type="button" @click="open">Start 3D widget</button>
        <button v-if="state === 'ready'" type="button" @click="scene.reset()">Reset widget and camera</button>
        <button v-if="state !== 'preview'" type="button" @click="close">
          {{ state === 'loading' ? 'Cancel' : 'Show preview' }}
        </button>
      </div>
    </div>
    <p class="widget-instructions">{{ example.instructions }}</p>
    <div class="widget-surface">
      <img v-if="state !== 'ready'" :src="withBase(example.image)" :alt="example.alt" width="880" height="550">
      <canvas v-if="state !== 'preview'" :key="kind" ref="canvas" :class="{ 'is-ready': state === 'ready' }"
        :aria-label="example.label + ' in an interactive VTK scene'" @contextmenu.prevent></canvas>
    </div>
    <p class="widget-status" role="status">{{ message }}</p>
    <figcaption>VTK.wasm runs the widgets and WebGL 2 rendering in the browser.</figcaption>
  </figure>
</template>

<style scoped>
.widget-examples { margin-block: 1.25rem 1.75rem; }
.widget-controls { display: flex; justify-content: space-between; flex-wrap: wrap; gap: .5rem .75rem; }
.widget-toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem .75rem; }
.widget-toolbar button {
  min-height: 40px;
  padding: .4rem .85rem;
  border: 1px solid var(--vp-c-divider);
  border-radius: 5px;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-bg-soft);
  font-weight: 600;
}
.widget-toolbar button:hover,
.widget-toolbar button[aria-pressed='true'] { border-color: var(--vp-c-brand-1); }
.widget-toolbar button[aria-pressed='true'] {
  background: var(--vp-c-brand-1);
  color: var(--vp-c-bg);
}
.widget-toolbar button:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.widget-surface {
  position: relative;
  aspect-ratio: 16 / 10;
  overflow: hidden;
  border-radius: 6px;
  background: #0b1117;
}
.widget-surface img, .widget-surface canvas {
  position: absolute;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
}
.widget-surface img { object-fit: contain; }
.widget-surface canvas { visibility: hidden; touch-action: none; }
.widget-surface canvas.is-ready { visibility: visible; }
.widget-examples .widget-instructions { margin: .6rem 0; }
.widget-examples .widget-status { margin: .4rem 0 0; }
.widget-examples .widget-status:empty { margin: 0; }
.widget-examples figcaption, .widget-status { color: var(--vp-c-text-2); font-size: .9rem; }
.widget-examples figcaption { margin-top: .4rem; }
</style>
