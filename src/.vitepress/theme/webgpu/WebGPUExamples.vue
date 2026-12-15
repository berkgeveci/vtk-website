<script setup>
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { data } from './gallery.data.js'

const props = defineProps({ section: String })
const group = computed(() => data.sections.find(item => item.id === props.section))
</script>

<template>
  <template v-if="group">
    <div class="figures">
      <figure v-for="image in group.images" :key="image.file">
        <a :href="withBase(image.full)" :aria-label="'Full-resolution image of ' + image.title">
          <img :src="withBase(image.thumb)" :alt="image.caption" loading="lazy" decoding="async">
        </a>
        <figcaption><strong>{{ image.title.replace(/\.$/, '') }}</strong> {{ image.caption }}
          <a v-if="image.sourceUrl" :href="image.sourceUrl">Source code</a>
        </figcaption>
      </figure>
    </div>
    <details>
      <summary>Example program, VTK revision and data credits</summary>
      <p><a :href="group.programUrl">{{ group.program }}</a> · {{ group.vtk }}</p>
      <ul>
        <li v-for="dataset in group.datasets" :key="dataset.landing + dataset.title">
          <a :href="dataset.landing">{{ dataset.title }}</a>. {{ dataset.credit }}. {{ dataset.license }}
        </li>
        <li v-for="credit in group.credits" :key="credit">{{ credit }}</li>
      </ul>
      <a v-if="group.originalsUrl" :href="group.originalsUrl">Original native captures</a>
    </details>
  </template>
  <ul v-else class="scenes" aria-label="Interactive scenes">
    <li v-for="scene in data.scenes" :key="scene.id">
      <a :href="withBase('/webgpu-examples/viewer.html#live/' + scene.id)" target="_self">
        <img :src="withBase('/webgpu-examples/live/posters/' + scene.id + '-thumb.jpg')" alt="" loading="lazy">
        <strong>{{ scene.title }}</strong><span>{{ scene.kicker }}</span>
      </a>
    </li>
  </ul>
</template>

<style scoped>
.figures, .vp-doc .scenes {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr));
  gap: 1.75rem 1.25rem;
  padding: 0;
}
.vp-doc .scenes { list-style: none; }
.figures figure, .scenes li { min-width: 0; margin: 0; }
.figures img, .scenes img { width: 100%; aspect-ratio: 16/10; object-fit: contain; background: var(--vp-c-bg-soft); border-radius: 6px; }
.scenes img { object-fit: cover; }
.scenes a { display: block; text-decoration: none; }
.scenes span, .scenes strong, figcaption strong { display: block; }
figcaption, .scenes span { line-height: 1.5; color: var(--vp-c-text-2); }
figcaption, .scenes strong { margin-top: .5rem; }
figcaption strong { color: var(--vp-c-text-1); }
details { margin: 1.25rem 0; overflow-wrap: anywhere; }
summary { cursor: pointer; font-weight: 600; }
</style>
