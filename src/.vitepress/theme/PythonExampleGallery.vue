<script setup lang="ts">
import { withBase } from 'vitepress'
import { learnExamples } from './learnExamples'
</script>

<template>
  <ul class="example-gallery" role="list">
    <li v-for="example in learnExamples" :key="example.slug">
      <a :href="withBase(example.link)" :aria-labelledby="'lesson-' + example.slug">
        <img :src="withBase('/learn/figures/' + example.image)" :alt="example.alt" loading="lazy">
        <strong :id="'lesson-' + example.slug">{{ example.title }}</strong>
        <span>{{ example.caption }}</span>
      </a>
    </li>
  </ul>
</template>

<style scoped>
.vp-doc .example-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr));
  gap: 2rem 1.5rem;
  margin: 1.5rem 0 2.5rem;
  padding: 0;
  list-style: none;
}
.example-gallery li { min-width: 0; margin: 0; }
.example-gallery a { display: block; height: 100%; text-decoration: none; }
.example-gallery img {
  width: 100%;
  aspect-ratio: 20 / 13;
  object-fit: contain;
  background: white;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
}
.example-gallery strong {
  display: block;
  margin-top: .65rem;
  font-size: 1.1rem;
  line-height: 1.35;
  color: var(--vp-c-brand-1);
}
.example-gallery span {
  display: block;
  margin-top: .3rem;
  color: var(--vp-c-text-2);
  font-weight: 400;
  line-height: 1.5;
}
.example-gallery a:hover strong,
.example-gallery a:focus-visible strong { text-decoration: underline; text-underline-offset: 3px; }
.example-gallery a:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 4px; }
</style>
