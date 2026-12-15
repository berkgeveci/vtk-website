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

// Preserve the viewer's scene controls, lightbox and static fallback. Its
// relative asset URLs work both at vtk.org and under a GitHub Pages prefix.
const page = readFileSync(join(source, 'docs/index.html'), 'utf8')
const brand = /<a class="brand" href="#live">[\s\S]*?<\/a>/
if (!brand.test(page)) throw new Error('The upstream WebGPU viewer navigation has changed')
const back = '<a class="brand" href="../gallery/webgpu.html">VTK <span>WebGPU example gallery</span></a>'
writeFileSync(join(output, 'viewer.html'), page.replace(brand, back))
execFileSync('git', ['-C', source, 'archive', '--format=zip', '--prefix=vtk-webgpu-examples/',
  '--output=' + join(output, 'examples.zip'), 'HEAD', 'demos', 'data', 'README.md'])
