import { execFileSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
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

function adaptModule(name, original, replacement, outputName = name) {
  const code = readFileSync(join(source, 'docs/live', name), 'utf8')
  if (!code.includes(original)) throw new Error(`The upstream gallery module ${name} has changed`)
  writeFileSync(join(output, 'live', outputName), code.replace(original, replacement))
}
// The gallery's entry point resolves assets relative to its own module. A
// separate URL also lets browsers keep their cached original viewer script.
adaptModule('app.js', "new URL('./', document.baseURI)", "new URL('../', import.meta.url)", 'gallery.js')

// Vite serves .rgbe.gz with Content-Encoding: gzip, so fetch may already
// have decoded the lighting texture. The viewer still checks its raw size.
adaptModule('assets.js', 'const raw = await gunzip(bytes);',
  'const raw = bytes.length === width * height * 4 ? bytes : await gunzip(bytes);')

const original = readFileSync(join(source, 'docs/index.html'), 'utf8')
const revision = execFileSync('git', ['-C', source, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim()
const gallery = original
  .replaceAll('sankhesh/vtk-demo-images/tree/main/', `sankhesh/vtk-demo-images/tree/${revision}/`)
  .replace('</head>', '<link rel="stylesheet" href="../gallery/webgpu.css">\n</head>')
  .replace('<h1>', '<h1 id="webgpu-example-gallery">')
  .replace(/(<nav class="section-nav"[^>]*>.*?)<\/nav>/s, '$1 <a href="#run-the-examples-locally">Download examples</a></nav>')
  .replace('<a class="brand" href="#live">', '<a class="brand" href="../" aria-label="VTK home">')
  .replace('<div class="stage-shell">', '<div class="stage-shell" id="interactive-scenes">')
  .replace('<footer id="data">', `<footer id="data">
<h2 id="run-the-examples-locally">Run the examples locally</h2>
<p><a href="examples.zip" download>Download the Python and C++ examples</a>, including render scripts and dataset credits.
To fetch the transparency datasets, run <code>python3 data/fetch.py --demo deep-framebuffer</code> from the extracted directory.</p>
<p>Gallery by Sankhesh Jhaveri. <a href="../whats-new/#web-rendering">What’s new in VTK X</a> · <a href="../features/rendering.html">Rendering in VTK</a></p>`)
if (!gallery.includes('id="run-the-examples-locally"') || !gallery.includes('aria-label="VTK home"')) {
  throw new Error('The upstream gallery navigation or footer has changed')
}
writeFileSync(join(output, 'viewer.html'), gallery)

const galleryDir = join(root, 'src/public/gallery')
mkdirSync(galleryDir, { recursive: true })
const galleryPage = gallery
  .replaceAll('"live/app.js"', '"live/gallery.js"')
  .replace(/(href|src|data-preview)="(style\.css|examples\.zip|(?:live|renders)\/[^"]+)"/g,
    '$1="../webgpu-examples/$2"')
writeFileSync(join(galleryDir, 'webgpu.html'), galleryPage)
execFileSync('git', ['-C', source, 'archive', '--format=zip', '--prefix=vtk-webgpu-examples/',
  '--output=' + join(output, 'examples.zip'), 'HEAD', 'demos', 'data', 'README.md'])
