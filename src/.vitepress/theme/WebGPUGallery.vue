<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { withBase } from 'vitepress'

const frame = ref(null)
const stageUrl = ref('')
const article = ref(null)
const dialog = ref(null)
const selected = ref(null)
let figures = []
let current = 0
let sizing

function sceneHash() {
  return /^#live\/[\w-]+$/.test(location.hash) ? location.hash : ''
}

function followSceneLink() {
  const hash = sceneHash()
  if (!hash || !frame.value) return
  const child = frame.value.contentWindow
  if (child?.document.querySelector('#live')) {
    child.history.replaceState(null, '', hash)
    child.dispatchEvent(new child.HashChangeEvent('hashchange'))
  }
  frame.value.scrollIntoView({ block: 'start' })
}

function sceneSelected(event) {
  const hash = '#live/' + event.detail
  history.replaceState(history.state, '', hash)
}

function measureStage() {
  const hero = frame.value?.contentDocument?.getElementById('live')
  if (!hero) return
  sizing?.disconnect()
  sizing = new ResizeObserver(() => {
    frame.value?.style.setProperty('--mobile-stage-height', hero.offsetHeight + 'px')
  })
  sizing.observe(hero)
}

function selectFigure(index) {
  current = (index + figures.length) % figures.length
  const figure = figures[current]
  const link = figure.querySelector('a')
  const image = link.querySelector('img')
  selected.value = {
    full: link.href,
    preview: link.dataset.preview || link.href,
    alt: image.alt,
    title: figure.querySelector('strong').textContent
  }
}

function handleArticleLink(event) {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  // Clicking a permalink for the current scene still needs to return to the viewer.
  const sceneLink = event.target.closest('a[href^="#live/"]')
  if (sceneLink && sceneLink.hash === sceneHash()) {
    frame.value?.scrollIntoView({ block: 'start' })
    return
  }
  const link = event.target.closest('.gallery figure > a')
  if (!link) return
  event.preventDefault()
  selectFigure(figures.indexOf(link.parentElement))
  dialog.value.showModal()
}

onMounted(() => {
  stageUrl.value = withBase('/webgpu-examples/stage.html') + sceneHash()
  figures = Array.from(article.value.querySelectorAll('.gallery figure'))
  window.addEventListener('hashchange', followSceneLink)
})
onBeforeUnmount(() => {
  sizing?.disconnect()
  window.removeEventListener('hashchange', followSceneLink)
})
</script>

<template>
  <main class="webgpu-page">
    <header class="gallery-bar">
      <div class="atlas-wrap gallery-bar-inner">
        <div class="gallery-path">
          <a :href="withBase('/features/rendering.html')">Rendering</a>
          <span aria-hidden="true">/</span>
          <slot name="title" />
        </div>
        <nav aria-label="WebGPU gallery">
          <a href="#live">Live scenes</a>
          <a href="#gallery">Figures</a>
          <a href="#run-the-examples-locally">Download examples</a>
        </nav>
      </div>
    </header>
    <section id="live" aria-label="Interactive scenes">
      <div id="interactive-scenes">
        <iframe v-if="stageUrl" ref="frame" :src="stageUrl" title="Interactive VTK WebGPU scenes"
          allow="fullscreen" allowfullscreen @load="measureStage" @scene-select="sceneSelected"></iframe>
        <noscript>Enable JavaScript to interact with the scenes, or <a href="#gallery">browse the rendered examples</a>.</noscript>
      </div>
    </section>
    <article ref="article" class="atlas-wrap gallery-article vp-doc" @click="handleArticleLink">
      <slot />
    </article>
    <dialog ref="dialog" class="figure-lightbox" aria-label="Image viewer"
      @click.self="dialog.close()" @keydown.left.prevent="selectFigure(current - 1)" @keydown.right.prevent="selectFigure(current + 1)">
      <button class="close-lightbox" aria-label="Close image viewer" autofocus @click="dialog.close()">×</button>
      <figure v-if="selected">
        <img :src="selected.preview" :alt="selected.alt">
        <figcaption><strong>{{ selected.title }}</strong> {{ selected.alt }}
          <a :href="selected.full">Full-resolution PNG</a></figcaption>
      </figure>
      <button class="previous" aria-label="Previous image" @click="selectFigure(current - 1)">‹</button>
      <button class="next" aria-label="Next image" @click="selectFigure(current + 1)">›</button>
    </dialog>
  </main>
</template>

<style scoped>
.gallery-bar { background: var(--vp-c-bg-soft); border-bottom: 1px solid var(--vp-c-divider); }
.gallery-bar-inner, .gallery-path, .gallery-bar nav { display: flex; align-items: center; }
.gallery-bar-inner { min-height: 44px; gap: 6px 20px; justify-content: space-between; flex-wrap: wrap; padding-block: 8px; }
.gallery-path { gap: .6rem; }
.gallery-path span { color: var(--vp-c-text-3); }
.gallery-path :deep(h1) { font-size: 1rem; font-weight: 650; }
.gallery-path :deep(.header-anchor) { display: none; }
.gallery-bar a { color: var(--vp-c-brand-1); font-size: .88rem; font-weight: 550; }
.gallery-bar nav { gap: 1rem; flex-wrap: wrap; }
.gallery-bar a:hover, .figure-lightbox a:hover { text-decoration: underline; }
#live { background: var(--atlas-ink); color: white; }
iframe, #live { scroll-margin-top: calc(var(--vp-layout-top-height) + var(--vp-nav-height)); }
iframe { display: block; width: 100%; border: 0; height: max(580px, calc(100svh - var(--vp-layout-top-height) - var(--vp-nav-height) - 44px)); }
.gallery-article { padding-block: clamp(30px, 4vw, 60px); }
.gallery-article :deep(h2:first-child) { margin-top: 0; border: 0; }
.gallery-article :deep(p), .gallery-article :deep(details) { max-width: 78ch; }
.gallery-article :deep(.gallery) { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 310px), 1fr)); gap: 24px; margin-block: 26px; }
.gallery-article :deep(figure) { min-width: 0; margin: 0; }
.gallery-article :deep(figure > a) { display: block; border-radius: 6px; overflow: hidden; background: var(--atlas-ink); }
.gallery-article :deep(figure img) { display: block; width: 100%; aspect-ratio: 1.8; object-fit: contain; }
.gallery-article :deep(figcaption) { color: var(--vp-c-text-2); font-size: .9rem; line-height: 1.5; padding-block: 9px; }
.gallery-article :deep(figcaption strong) { color: var(--vp-c-text-1); }
.gallery-article :deep(.size) { display: block; font-size: .8rem; margin-top: 3px; }
.gallery-article :deep(.live-links a) { margin-inline-start: .6rem; }
.gallery-article :deep(details) { color: var(--vp-c-text-2); font-size: .9rem; overflow-wrap: anywhere; }
.gallery-article :deep(summary) { cursor: pointer; color: var(--vp-c-brand-1); font-weight: 600; }
.gallery-article :deep(dt) { font-weight: 600; margin-top: 8px; }
.figure-lightbox { position: fixed; inset: 0; width: min(100vw, 1500px); max-width: 100%; max-height: 100dvh; margin: auto; padding: 48px 64px; border: 0; border-radius: 8px; background: var(--atlas-ink); color: white; text-align: center; }
.figure-lightbox::backdrop { background: rgb(4 12 18 / 90%); }
.figure-lightbox img { margin: auto; max-height: calc(100dvh - 200px); object-fit: contain; }
.figure-lightbox figcaption { padding-top: 12px; line-height: 1.45; }
.figure-lightbox a { display: block; color: var(--atlas-mint); }
.figure-lightbox button { position: absolute; width: 40px; height: 40px; color: white; font-size: 28px; }
.close-lightbox { top: 4px; right: 8px; }
.previous, .next { top: calc(50% - 20px); }
.previous { left: 8px; } .next { right: 8px; }
@media (max-width: 960px) {
  iframe { height: var(--mobile-stage-height, 950px); }
}
@media (max-width: 600px) {
  .gallery-bar-inner { gap: 3px; flex-direction: column; align-items: flex-start; }
  .figure-lightbox { padding: 48px 12px 56px; }
  .previous, .next { top: auto; bottom: 4px; }
}
</style>
