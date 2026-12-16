<script setup>
import { withBase } from 'vitepress'

// The local renders and the upstream scripts use the same Tack revision.
const source = 'https://github.com/Kitware/tack/blob/892054153695b88423db43f7604f9892c3ca0313/docs/gallery/'
defineProps({
  image: String,
  title: String,
  alt: String,
  script: String,
  featured: Boolean,
  // The folder under /gallery/ that holds the image.
  folder: { type: String, default: 'tack' }
})
</script>

<template>
  <figure class="tack-figure">
    <a :href="withBase(`/gallery/${folder}/` + image)" :aria-label="'Enlarge ' + title">
      <img :src="withBase(`/gallery/${folder}/` + image)" :alt="alt"
        :loading="featured ? 'eager' : 'lazy'" :fetchpriority="featured ? 'high' : 'auto'" decoding="async">
    </a>
    <figcaption>
      <strong>{{ title }}</strong>
      <slot />
      <a :href="script.startsWith('/') ? withBase(script) : source + script"
        :download="script.startsWith('/') ? '' : undefined" :aria-label="'Python example for ' + title">Python example</a>
      <details v-if="$slots.code" class="tack-code">
        <summary>Show the code</summary>
        <div class="vp-doc"><slot name="code" /></div>
      </details>
    </figcaption>
  </figure>
</template>
