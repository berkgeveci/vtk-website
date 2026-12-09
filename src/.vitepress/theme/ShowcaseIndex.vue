<script setup lang="ts">
import { withBase } from 'vitepress'
import { computed, ref } from 'vue'
import { showcases } from './showcases'

const domain = ref('')
const domains = [...new Set(showcases.map((item) => item.domain))].sort()
const visibleShowcases = computed(() =>
  domain.value ? showcases.filter((item) => item.domain === domain.value) : showcases
)
</script>

<template>
  <main class="atlas atlas-wrap showcase-collection">
    <h1>Showcases</h1>
    <p class="collection-intro">Explore what VTK reveals in research data, from the structure of a joint to the interior of a planet.</p>
    <label class="collection-filter">
      <span>Filter by field</span>
      <select v-model="domain">
        <option value="">All fields</option>
        <option v-for="field in domains" :key="field">{{ field }}</option>
      </select>
    </label>
    <div class="collection-grid">
      <a v-for="item in visibleShowcases" :key="item.link" :href="withBase(item.link)">
        <img :src="withBase('/showcase/' + item.image)" :alt="item.alt" width="1100" height="860" loading="lazy">
        <div><span class="domain-label">{{ item.domain }}</span><h2>{{ item.title }}</h2><p>{{ item.description }}</p></div>
      </a>
    </div>
  </main>
</template>
