<script setup>
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'

// Counts from parallel-knee.py on the bundled Visible Woman scan, at intensity 77.5.
const runs = {
  single: { label: 'One rank', edges: [0, 200], counts: [315106] },
  equal: { label: 'Four equal slabs', edges: [0, 50, 100, 150, 200], counts: [28594, 86026, 135726, 64760] },
  balanced: { label: 'Four slabs by output', edges: [0, 89, 110, 144, 200], counts: [77252, 79472, 79656, 78726] }
}
const colors = ['#63b2d5', '#efbc6d', '#78ccb5', '#ce9bb5']
const selected = ref('equal')
const run = computed(() => runs[selected.value])
const total = computed(() => run.value.counts.reduce((sum, count) => sum + count, 0))
const percent = count => 100 * count / total.value
const number = new Intl.NumberFormat('en-US')
</script>

<template>
  <figure class="partition-example">
    <fieldset>
      <legend>Partition the scan</legend>
      <label v-for="(option, key) in runs" :key="key">
        <input v-model="selected" type="radio" name="knee-partition" :value="key">
        <span>{{ option.label }}</span>
      </label>
    </fieldset>
    <div class="partition-result">
      <img :src="withBase('/capabilities/knee-slabs-' + selected + '.webp')" width="720" height="600"
        :alt="selected === 'single' ? 'The entire knee isosurface in blue.' : 'Knee isosurface divided into four colored slabs, ordered by rank from bottom to top.'">
      <div class="partition-counts">
        <strong>Triangles per rank</strong>
        <ul>
          <li v-for="(count, rank) in run.counts" :key="rank">
            <div><span>Rank {{ rank }} <small>· planes {{ run.edges[rank] }}–{{ run.edges[rank + 1] }}</small></span>
              <b>{{ number.format(count) }}</b></div>
            <div class="partition-track" aria-hidden="true"><span :style="{ width: percent(count) + '%', backgroundColor: colors[rank] }"></span></div>
          </li>
        </ul>
        <p>Total <b>{{ number.format(total) }}</b></p>
        <span class="visually-hidden" role="status">{{ run.label }}. Largest share of triangles per rank {{ percent(Math.max(...run.counts)).toFixed(1) }} percent.</span>
      </div>
    </div>
    <figcaption>Colors identify the rank that produced each slab, starting with rank 0 at the bottom. The pieces are spaced apart to show the cuts. Each bar gives a rank’s share of the total triangle count.</figcaption>
  </figure>
</template>

<style scoped>
.partition-example { margin: 1.25rem 0; }
.partition-example fieldset { margin: 0 0 .75rem; padding: 0; border: 0; }
.partition-example legend { margin-bottom: .4rem; font-weight: 600; }
.partition-example label { position: relative; display: inline-block; margin: 0 .4rem .35rem 0; cursor: pointer; }
.partition-example input { position: absolute; opacity: 0; }
.partition-example label span { display: block; padding: .45rem .8rem; border: 1px solid var(--vp-c-divider); border-radius: 5px; color: var(--vp-c-text-1); font-size: .9rem; }
.partition-example input:checked + span { border-color: var(--vp-c-brand-1); background: var(--vp-c-brand-1); color: var(--vp-c-bg); }
.partition-example input:focus-visible + span { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.partition-result { display: grid; grid-template-columns: 1fr 1.1fr; align-items: stretch; overflow: hidden; border-radius: 6px; background: var(--vp-c-bg-soft); }
.partition-result img { width: 100%; height: 100%; object-fit: contain; background: #0d161d; }
.partition-counts { align-self: center; padding: 1rem 1.4rem; font-variant-numeric: tabular-nums; }
.partition-counts ul { margin: .65rem 0; padding: 0; list-style: none; }
.partition-counts li { margin: 0 0 .55rem; font-size: .9rem; }
.partition-counts li > div:first-child, .partition-counts p { display: flex; align-items: baseline; justify-content: space-between; gap: .5rem; }
.partition-counts small { color: var(--vp-c-text-2); }
.partition-track { height: .45rem; overflow: hidden; background: var(--vp-c-divider); border-radius: 2px; }
.partition-track span { display: block; height: 100%; }
.partition-counts p { margin: .85rem 0 0; padding-top: .45rem; border-top: 1px solid var(--vp-c-divider); }
.partition-example figcaption { margin-top: .5rem; font-size: .9rem; color: var(--vp-c-text-2); line-height: 1.5; }
@media (max-width: 670px) {
  .partition-result { grid-template-columns: 1fr; }
  .partition-result img { height: 220px; }
  .partition-counts { padding: .8rem 1rem; }
}
</style>
