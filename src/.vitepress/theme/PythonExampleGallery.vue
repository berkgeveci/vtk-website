<script setup lang="ts">
import { withBase } from 'vitepress'

const examples = [
  {
    slug: 'mesh-quality', image: 'mesh-quality.webp', title: 'Find a distorted mesh element',
    alt: 'An equilateral triangle beside a nearly flat triangle.',
    caption: 'Use aspect ratio to pick out the thin triangle and recover its simulation element ID.'
  },
  {
    slug: 'mesh-connectivity', image: 'mesh-connectivity.webp', title: 'Count disconnected pieces of a mesh',
    alt: 'Two teal triangles share an edge. An orange triangle sits apart.',
    caption: 'Change one point ID to join two regions, then count the cells in each piece.'
  },
  {
    slug: 'landmark-registration', image: 'landmark-registration.webp', title: 'Align two coordinate systems from landmarks',
    alt: 'Paired plots show a landmark triangle turning a quarter turn between coordinate systems.',
    caption: 'Fit a rigid transform from four landmarks and predict the position of a fifth.'
  },
  {
    slug: 'boundary-edges', image: 'boundary-edges.webp', title: 'Find the open boundary of a surface',
    alt: 'Three orange edges outline the missing face of a blue tetrahedron.',
    caption: 'Remove one face and draw the three exposed edges over the remaining surface.'
  },
  {
    slug: 'label-surfaces', image: 'label-surfaces.webp', title: 'Extract surfaces from a labeled image',
    alt: 'Turquoise and orange triangulated shells enclose two blocks of labeled samples.',
    caption: 'Extract a shell for each material and measure how image spacing changes its bounds.'
  },
  {
    slug: 'torus-section', image: 'torus-section.webp', title: 'Slice a surface and save the curves',
    alt: 'Two orange rings follow a horizontal cut through a translucent blue torus.',
    caption: 'Use a plane to cut the inner and outer walls of a torus and write both curves to disk.'
  },
  {
    slug: 'reverse-flow-cells', image: 'reverse-flow-cells.png', title: 'Measure the area of reversed flow',
    alt: 'A rust-colored patch marks the reversed-flow cells along the wall ahead of a fin.',
    caption: 'Select cells where fluid moves upstream and integrate their area.'
  },
  {
    slug: 'terrain-transect', image: 'terrain-transect.png', title: 'Sample elevation along a transect',
    alt: 'A line across a crater elevation map appears beside its sampled height profile.',
    caption: 'Sample a line across Mount St. Helens and save the elevation profile to CSV.'
  },
  {
    slug: 'seeded-streamlines', image: 'seeded-streamlines.webp', title: 'Trace streamlines from seed points',
    alt: 'Three turquoise arcs follow a rotating field from orange seed points.',
    caption: 'Move the seeds in a rotating vector field and compare the paths they trace.'
  }
]
</script>

<template>
  <ul class="example-gallery" role="list">
    <li v-for="example in examples" :key="example.slug">
      <a :href="withBase('/learn/' + example.slug + '.html')" :aria-labelledby="'lesson-' + example.slug">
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
