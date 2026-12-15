import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const source = new URL('../../../../external/vtk-webgpu-gallery/', import.meta.url)
const read = path => JSON.parse(readFileSync(new URL(path, source), 'utf8'))

export default {
  load() {
    const { repository, sections } = read('site/gallery.json')
    const { scenes } = read('site/live/scenes.json')
    const { datasets } = read('data/datasets.json')
    const revision = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: fileURLToPath(source), encoding: 'utf8' }).trim()
    const code = repository + '/tree/' + revision + '/'
    return {
      scenes: scenes.map(({ id, title, kicker }) => ({ id, title, kicker })),
      sections: sections.map(section => ({
        ...section,
        programUrl: code + section.program,
        originalsUrl: section.originals && code + section.originals,
        datasets: section.datasets.map(id => {
          const { landing, title, credit, license } = datasets.find(item => item.id === id)
          return { landing, title, credit, license }
        }),
        images: section.images.map(image => ({
          ...image,
          sourceUrl: image.source && code + 'demos/' + section.demo + '/' + image.source,
          full: '/webgpu-examples/renders/' + section.demo + '/' + image.file,
          thumb: '/webgpu-examples/renders/' + section.demo + '/thumbs/' + image.file.replace(/\.png$/, '.jpg')
        }))
      }))
    }
  }
}
