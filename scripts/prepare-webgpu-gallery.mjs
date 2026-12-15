import { execFileSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'

const root = fileURLToPath(new URL('../', import.meta.url))
const source = join(root, 'external/vtk-webgpu-gallery')
const output = join(root, 'src/public/webgpu-examples')
if (!existsSync(join(source, 'docs/index.html'))) {
  throw new Error('Initialize the WebGPU examples with git submodule update --init external/vtk-webgpu-gallery')
}
mkdirSync(output, { recursive: true })
for (const name of ['live', 'renders', 'vendor', 'style.css']) {
  cpSync(join(source, 'docs', name), join(output, name), { recursive: true })
}

function replace(text, original, replacement) {
  if (!text.includes(original)) throw new Error(`The upstream gallery has changed near ${original}`)
  return text.replace(original, replacement)
}

const read = path => readFileSync(join(source, 'docs', path), 'utf8')
// Keep the WASM runtime in its own browsing context. Scene permalinks and
// page scrolling belong to the VTK site, including on a narrow screen.
let app = read('live/app.js')
for (const [original, replacement] of [
  ['  installTopbar();', ''],
  ['  installLightbox();', ''],
  ["history.replaceState(null, '', `#live/${scene.id}`)", "window.frameElement?.dispatchEvent(new CustomEvent('scene-select', { detail: scene.id }))"],
  ["card.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'smooth' })", "ui.rail.scrollTo({ left: card.offsetLeft - (ui.rail.clientWidth - card.offsetWidth) / 2, behavior: 'smooth' })"],
  ["  if (requested) (matchMedia('(max-width: 960px)').matches ? $('.stage-shell') : ui.hero).scrollIntoView();", '']
]) app = replace(app, original, replacement)
writeFileSync(join(output, 'live/stage.js'), app)

// Vite may already have decoded a .rgbe.gz lighting texture.
writeFileSync(join(output, 'live/assets.js'), replace(read('live/assets.js'),
  'const raw = await gunzip(bytes);', 'const raw = bytes.length === width * height * 4 ? bytes : await gunzip(bytes);'))

const original = read('index.html')
const hero = original.match(/<section class="hero"[\s\S]*?<\/section>/)?.[0]
if (!hero) throw new Error('The upstream live scene is missing')
writeFileSync(join(output, 'stage.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Live WebGPU scenes | VTK</title>
<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="../gallery/webgpu.css"></head>
<body>${hero
  .replace(/<h1>.*?<\/h1>/, '<h1>Materials, light and transparency</h1>')
  .replace(/<p class="lede">.*?<\/p>/, '<p class="lede">Rotate the scene and change its lighting or materials. VTK renders each change on your GPU.</p>')}
<script type="module" src="live/stage.js"></script></body></html>`)

// Old bookmarks should open the branded page with the same scene or section.
writeFileSync(join(output, 'viewer.html'), `<!doctype html><html lang="en"><head>
<meta charset="utf-8"><title>WebGPU gallery | VTK</title>
<script>location.replace('../gallery/webgpu.html' + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0;url=../gallery/webgpu.html"></head>
<body><a href="../gallery/webgpu.html">Open the VTK WebGPU gallery</a></body></html>`)
// Older checkouts generated a second HTML page that shadows the VitePress route.
rmSync(join(root, 'src/public/gallery/webgpu.html'), { force: true })

const revision = execFileSync('git', ['-C', source, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim()
const sections = [...original.matchAll(/<section class="gallery-section" id="([\w-]+)">\s*<header class="section-head">\s*<p class="section-index">\d+<\/p>\s*<h2>(.*?)<\/h2>([\s\S]*?)<\/section>/g)]
if (!sections.length || sections.length !== original.split('class="gallery-section"').length - 1) {
  throw new Error('The upstream figure sections have changed')
}
const figures = sections.map(([, id, title, content]) => {
  const body = content.replace('</header>', '')
    .replaceAll('sankhesh/vtk-demo-images/tree/main/', `sankhesh/vtk-demo-images/tree/${revision}/`)
    .replace(/(href|src|data-preview)="(renders\/[^"]+)"/g, `:$1="withBase('/webgpu-examples/$2')"`)
  return `## ${title} {#${id}}\n\n<div class="figure-group">\n${body.trim()}\n</div>`
}).join('\n\n')
writeFileSync(join(root, 'src/gallery/_webgpu-figures.inc'), figures + '\n')
execFileSync('git', ['-C', source, 'archive', '--format=zip', '--prefix=vtk-webgpu-examples/',
  '--output=' + join(output, 'examples.zip'), 'HEAD', 'demos', 'data', 'README.md'])
