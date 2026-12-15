<script setup>
import { ref } from 'vue'

defineProps({ fullLabel: { type: String, default: 'Open full-size image' } })
const content = ref(null)
const dialog = ref(null)
const selected = ref(null)
let links = []
let current = 0

function selectFigure(index) {
  current = (index + links.length) % links.length
  const link = links[current]
  selected.value = {
    full: link.href,
    preview: link.dataset.preview || link.href,
    alt: link.querySelector('img').alt,
    title: link.parentElement.querySelector('figcaption strong').textContent
  }
}

function openFigure(event) {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  const link = event.target.closest('figure > a')
  if (!link) return
  links = Array.from(content.value.querySelectorAll('figure > a'))
  event.preventDefault()
  selectFigure(links.indexOf(link))
  dialog.value.showModal()
}
</script>

<template>
  <div ref="content" @click="openFigure"><slot /></div>
  <dialog ref="dialog" class="figure-lightbox" aria-label="Image viewer"
    @click.self="dialog.close()" @keydown.left.prevent="selectFigure(current - 1)" @keydown.right.prevent="selectFigure(current + 1)">
    <button class="close-lightbox" aria-label="Close image viewer" autofocus @click="dialog.close()">×</button>
    <figure v-if="selected">
      <img :src="selected.preview" :alt="selected.alt">
      <figcaption><strong>{{ selected.title }}</strong> {{ selected.alt }}
        <a :href="selected.full">{{ fullLabel }}</a></figcaption>
    </figure>
    <button class="previous" aria-label="Previous image" @click="selectFigure(current - 1)">‹</button>
    <button class="next" aria-label="Next image" @click="selectFigure(current + 1)">›</button>
  </dialog>
</template>

<style scoped>
.figure-lightbox { position: fixed; inset: 0; width: min(100vw, 1500px); max-width: 100%; max-height: 100dvh; margin: auto; padding: 48px 64px; border: 0; border-radius: 8px; background: var(--atlas-ink); color: white; text-align: center; }
.figure-lightbox::backdrop { background: rgb(4 12 18 / 90%); }
.figure-lightbox img { margin: auto; max-height: calc(100dvh - 200px); object-fit: contain; }
.figure-lightbox figcaption { padding-top: 12px; line-height: 1.45; }
.figure-lightbox a { display: block; color: var(--atlas-mint); }
.figure-lightbox button { position: absolute; width: 40px; height: 40px; color: white; font-size: 28px; }
.close-lightbox { top: 4px; right: 8px; }
.previous, .next { top: calc(50% - 20px); }
.previous { left: 8px; } .next { right: 8px; }
.figure-lightbox a:hover { text-decoration: underline; }
@media (max-width: 600px) {
  .figure-lightbox { padding: 48px 12px 56px; }
  .previous, .next { top: auto; bottom: 4px; }
}
</style>
