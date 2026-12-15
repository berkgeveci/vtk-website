<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'
import { showcases } from './showcases'

const selected = ref(0)
const featured = showcases.filter((item) => item.featured)
const story = computed(() => featured[selected.value])
const webgpu = '/whats-new/#web-rendering'
const capabilities = [
  {
    title: 'Data model',
    text: 'Work with images, polygonal surfaces, and structured or unstructured meshes in the same pipeline.',
    image: 'data-model.webp',
    alt: 'A curving grid of quads beside a mesh of irregular tetrahedra.',
    link: '/features/data-model.html'
  },
  {
    title: 'Rendering',
    text: 'Render surfaces and volumes in 3D, from interactive exploration to publication figures.',
    image: 'rendering.webp',
    alt: 'A shaded volume rendering reveals structure inside a scan.',
    link: '/features/rendering.html'
  },
  {
    title: 'Filters',
    text: 'Combine slicing, contouring, resampling, and other operations to reveal structure in your data.',
    image: 'filters.webp',
    alt: 'A branching orange isosurface with cyan contours on two cross-sections.',
    link: '/features/filters.html'
  },
  {
    title: 'I/O',
    text: 'Read and write formats across imaging, simulation, and geospatial workflows.',
    image: 'data-io.webp',
    alt: 'Three imported datasets showing terrain elevation, gear geometry, and a DICOM image.',
    link: '/features/io.html'
  }
]
const backends = [
  { name: 'Metal', platform: 'macOS' },
  { name: 'Vulkan', platform: 'Linux' },
  { name: 'Direct3D 12', platform: 'Windows' }
]
const advances = [
  { title: 'Views and representations', text: 'Show surfaces and volumes in one scene, with a shared camera and independent appearance settings.', link: 'views-and-representations' },
  { title: 'A more natural Python API', text: 'Build meshes from NumPy, work with named fields, and connect filters with a single operator.', link: 'pythonic-vtk' },
  { title: 'VTK in the browser', text: 'Run compiled VTK pipelines in the browser with WebAssembly.', link: 'webassembly' },
  { title: 'GPU computing with Tack', text: 'Follow work on moving scientific data processing onto the GPU.', link: 'gpu-computing' }
]
</script>

<template>
  <main class="atlas">
    <section class="atlas-hero">
      <div class="atlas-wrap hero-layout">
        <div class="hero-copy">
          <a class="release-link" :href="withBase(webgpu)">Looking ahead to VTK X · WebGPU rendering</a>
          <h1>The Visualization<br>Toolkit<span>.</span></h1>
          <p>Open-source software for exploring scientific data. Turn simulations, scans, and measurements into images you can investigate.</p>
          <div class="hero-actions">
            <a class="atlas-button" :href="withBase('/showcases/')">Explore showcases</a>
            <a class="atlas-secondary" :href="withBase('/learn/')">Start using VTK</a>
          </div>
        </div>
        <figure class="hero-figure">
          <a :href="withBase(story.link)" class="figure-link">
            <img :src="withBase('/showcase/' + story.image)" :alt="story.alt" width="1100" height="860" fetchpriority="high">
            <span class="figure-caption" aria-live="polite">{{ story.title }}</span>
          </a>
        </figure>
        <div class="scene-selector" role="group" aria-label="Choose a featured visualization">
          <button v-for="(item, index) in featured" :key="item.link" :aria-pressed="index === selected" @click="selected = index">
            <span class="selector-mark" aria-hidden="true"></span>{{ item.domain }}
          </button>
          <a class="scene-all" :href="withBase('/showcases/')">See all showcases</a>
        </div>
      </div>
    </section>
    <section class="atlas-wrap atlas-section atlas-capabilities" aria-labelledby="capabilities-heading">
      <div class="section-heading">
        <h2 id="capabilities-heading">What VTK does</h2>
        <a :href="withBase('/features/')">All capabilities</a>
      </div>
      <div class="capability-grid">
        <a v-for="item in capabilities" :key="item.link" :href="withBase(item.link)">
          <img :src="withBase('/capabilities/' + item.image)" :alt="item.alt" width="840" height="480" loading="lazy">
          <h3>{{ item.title }}</h3>
          <p>{{ item.text }}</p>
        </a>
      </div>
    </section>
    <section class="atlas-wrap atlas-section">
      <div class="section-heading"><h2>What’s new in VTK X</h2><a :href="withBase('/whats-new/')">All developments</a></div>
      <div class="webgpu-feature">
        <div>
          <h3>WebGPU rendering</h3>
          <p>VTK’s WebGPU renderer targets modern graphics APIs on desktop and runs in compatible browsers through VTK.wasm.</p>
          <a class="atlas-text-link" :href="withBase('/gallery/webgpu.html')">Explore the WebGPU example gallery</a>
        </div>
        <dl class="webgpu-backends" aria-label="Native graphics backends">
          <div v-for="backend in backends" :key="backend.name">
            <dt>{{ backend.platform }}</dt>
            <dd>{{ backend.name }}</dd>
          </div>
        </dl>
      </div>
      <div class="advance-grid">
        <a v-for="item in advances" :key="item.link" :href="withBase('/whats-new/#' + item.link)">
          <h3>{{ item.title }}</h3><p>{{ item.text }}</p>
        </a>
      </div>
    </section>
  </main>
</template>
