<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import catalog from './io-formats.json'

const query = ref('')
const provider = ref('')
const operation = ref('')
const page = ref(1)
const pageSize = 18
const resultCount = ref<HTMLElement | null>(null)
const providers = [...new Set(catalog.formats.map(format => format.provider))]

const entries = catalog.formats.map(format => ({
  ...format,
  searchText: [format.name, ...format.files, ...format.read, ...format.write,
    format.provider, format.implementation, format.notes].join(' ').toLowerCase(),
}))

const matches = computed(() => {
  const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean)
  return entries.filter(format => {
    if (provider.value && format.provider !== provider.value) return false
    if ((operation.value === 'read' || operation.value === 'both') && !format.read.length) return false
    if ((operation.value === 'write' || operation.value === 'both') && !format.write.length) return false
    return terms.every(term => term.startsWith('.')
      ? format.files.some(file => file.toLowerCase() === term)
      : format.searchText.includes(term))
  })
})

const start = computed(() => (page.value - 1) * pageSize)
const results = computed(() => matches.value.slice(start.value, start.value + pageSize))

watch([query, provider, operation], () => { page.value = 1 })

function changePage(offset: number) {
  page.value += offset
  resultCount.value?.focus()
}
</script>

<template>
  <div class="format-catalog">
    <div class="format-controls">
      <label>
        <span id="format-query-label">Search formats</span>
        <input v-model="query" type="search" aria-labelledby="format-query-label" placeholder="Try .nii.gz, CGNS, or vtkOpenFOAMReader">
      </label>
      <label>
        <span id="format-provider-label">Available through</span>
        <select v-model="provider" aria-labelledby="format-provider-label">
          <option value="">All providers</option>
          <option v-for="name in providers" :key="name" :value="name">{{ name }}</option>
        </select>
      </label>
      <label>
        <span id="format-operation-label">Operation</span>
        <select v-model="operation" aria-labelledby="format-operation-label">
          <option value="">Read or write</option>
          <option value="read">Can read or import</option>
          <option value="write">Can write or export</option>
          <option value="both">Can read and write</option>
        </select>
      </label>
    </div>

    <p ref="resultCount" class="format-count" role="status" tabindex="-1">
      <template v-if="matches.length">
        Showing {{ start + 1 }}–{{ start + results.length }} of {{ matches.length }} entries
      </template>
      <template v-else>No formats match these filters.</template>
    </p>

    <div v-if="results.length" class="format-results" role="region" aria-label="Format results" tabindex="0">
      <table role="table" aria-label="Scientific data formats and their readers and writers">
        <thead>
          <tr>
            <th scope="col">Format and extensions</th>
            <th scope="col">Read or import</th>
            <th scope="col">Write or export</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="entry in results" :key="entry.provider + entry.implementation + entry.name">
            <th scope="row">
              <a v-if="entry.url" :href="entry.url">{{ entry.name }}</a>
              <span v-else>{{ entry.name }}</span>
              <div class="format-extensions">
                <code v-for="file in entry.files" :key="file">{{ file }}</code>
              </div>
              <div class="format-provider">
                {{ entry.provider }}<template v-if="entry.provider !== 'ParaView'"> · {{ entry.implementation }}</template>
              </div>
              <div v-if="entry.notes" class="format-notes">{{ entry.notes }}</div>
            </th>
            <td v-for="direction in (['read', 'write'] as const)" :key="direction" :data-label="direction === 'read' ? 'Read or import' : 'Write or export'">
              <template v-if="entry[direction].length">
                <div v-for="handler in entry[direction]" :key="handler" class="format-handler">
                  <a v-if="entry.provider === 'VTK'" :href="'https://vtk.org/doc/nightly/html/class' + handler + '.html'">{{ handler }}</a>
                  <span v-else>{{ handler }}</span>
                </div>
              </template>
              <span v-else aria-label="No entry for this operation">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="matches.length > pageSize" class="format-pagination" aria-label="Format results pages">
      <button type="button" :disabled="page === 1" @click="changePage(-1)">Previous</button>
      <button type="button" :disabled="start + results.length >= matches.length" @click="changePage(1)">Next</button>
    </div>
    <p class="format-notes">
      Source revisions
      <a :href="'https://github.com/Kitware/VTK/tree/' + catalog.sources.vtk">VTK {{ catalog.sources.vtk.slice(0, 8) }}</a>
      ·
      <a :href="'https://github.com/Kitware/ParaView/tree/' + catalog.sources.paraview">ParaView {{ catalog.sources.paraview.slice(0, 8) }}</a>
    </p>
  </div>
</template>
