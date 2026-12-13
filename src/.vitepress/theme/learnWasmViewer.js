import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'
import { tissueScene, lorenzScene } from './learnVolumeScenes'

const scenes = {
  spring: [null, springScene],
  beam: ['beam-modes.vtp', beamScene], stress: ['point-load.vti', stressScene],
  tissue: ['head-ct.vti', tissueScene], lorenz: ['lorenz-samples.vtp', lorenzScene]
}

let nextCanvas = 0

function addMesh(vtk, renderer, mesh, color) {
  const mapper = vtk.vtkPolyDataMapper({ scalarVisibility: false })
  mapper.setInputData(mesh)
  const actor = vtk.vtkActor({ mapper })
  actor.getProperty().setColor(color)
  renderer.addActor(actor)
  return actor
}

function springScene(vtk, renderer) {
  const points = vtk.vtkPoints()
  for (let i = 0; i <= 120; i++) {
    const angle = 5 * Math.PI * i / 120
    points.insertNextPoint([1.3 * Math.cos(angle), 1.3 * Math.sin(angle), angle / 5])
  }
  const line = vtk.vtkLineSource({ points, resolution: 1 })
  const tube = vtk.vtkTubeFilter({ radius: 0.22, capping: 1, sidesShareVertices: 0 })
  tube.setInputConnection(0, line.getOutputPort(0))
  const triangles = vtk.vtkTriangleFilter()
  triangles.setInputConnection(0, tube.getOutputPort(0))
  const mapper = vtk.vtkPolyDataMapper({ scalarVisibility: false })
  mapper.setInputConnection(0, triangles.getOutputPort(0))
  const actor = vtk.vtkActor({ mapper })
  actor.getProperty().setColor([0.27, 0.84, 0.78])
  renderer.addActor(actor)
  return {
    center: [0, 0, Math.PI / 2], position: [-4, -8, 5], bounds: [-1.55, 1.55, -1.55, 1.55, -0.25, Math.PI + 0.25],
    update({ sides }) {
      tube.setNumberOfSides(sides)
      triangles.update()
      const mesh = triangles.getOutput()
      return `${points.getNumberOfPoints()} centerline points · ${sides} sides · ${mesh.getNumberOfPolys().toLocaleString('en-US')} triangles`
    }
  }
}

function beamScene(vtk, renderer, path) {
  const reader = vtk.vtkXMLPolyDataReader({ fileName: path })
  reader.update()
  const beam = reader.getOutput()
  const tips = []
  const zMax = beam.getBounds()[5]
  for (let i = 0; i < beam.getNumberOfPoints(); ++i) {
    const [, y, z] = beam.getPoint(i)
    if (Math.abs(z - zMax) < 1e-6) tips.push([i, y])
  }
  if (!tips.length) throw new Error('Missing beam tip')

  const reference = addMesh(vtk, renderer, beam, [0.35, 0.46, 0.52])
  reference.getProperty().setRepresentationToWireframe()
  const warp = vtk.vtkArrayCalculator({ coordinateResults: true })
  warp.setInputDataObject(beam)
  warp.addCoordinateVectorVariable('coords')
  warp.addVectorArrayName('mode1')
  warp.addVectorArrayName('mode3')
  const surface = addMesh(vtk, renderer, beam, [0.25, 0.87, 0.8])
  surface.getProperty().setEdgeVisibility(1)
  surface.getProperty().setEdgeColor([0.17, 0.24, 0.28])

  return {
    center: beam.getCenter(), position: [16, 9, 14], bounds: [-2, 5, -2, 3, 0, 10],
    update({ mode, scale }) {
      warp.setFunction(`coords + (${scale}) * ${mode}`)
      warp.update()
      const result = warp.getPolyDataOutput()
      surface.getMapper().setInputData(result)
      surface.getProperty().setColor(mode === 'mode1' ? [0.25, 0.87, 0.8] : [0.96, 0.84, 0.65])
      const dy = tips.map(([i, y]) => result.getPoint(i)[1] - y)
      return `Free-end y displacement: ${Math.min(...dy).toFixed(2)} to ${Math.max(...dy).toFixed(2)}`
    }
  }
}

function stressScene(vtk, renderer, path) {
  const reader = vtk.vtkXMLImageDataReader({ fileName: path })
  const sphere = vtk.vtkSphereSource({ thetaResolution: 24, phiResolution: 16 })
  sphere.update()
  const glyphs = vtk.vtkTensorGlyph({ scaleFactor: 32, clampScaling: true, maxScaleFactor: 2.25 })
  glyphs.setSourceData(sphere.getOutput())
  const cone = vtk.vtkConeSource({ center: [0, 0, 12], direction: [0, 0, -1], height: 3, radius: 0.6 })
  cone.update()
  addMesh(vtk, renderer, cone.getOutput(), [1, 0.39, 0.28])
  let surface
  return {
    center: [0, 0, 0], position: [50, 13, 12], bounds: [-10, 10, -10, 10, -10, 14],
    update({ slice }) {
      reader.updateExtent([slice, slice, 0, 7, 0, 7])
      const plane = reader.getOutput()
      if (plane.getNumberOfPoints() !== 64) throw new Error('Expected 64 tensor samples')
      glyphs.setInputData(plane)
      glyphs.update()
      const mesh = glyphs.getOutput()
      if (!surface) {
        surface = addMesh(vtk, renderer, mesh, [0.25, 0.87, 0.8])
        surface.getProperty().setAmbient(0.55)
        surface.getProperty().setDiffuse(0.45)
      } else {
        surface.getMapper().setInputData(mesh)
      }
      const [lo, hi] = plane.getScalarRange()
      return `64 tensors at x = ${plane.getBounds()[0].toFixed(2)} · effective stress ${lo.toFixed(3)} to ${hi.toFixed(3)}`
    }
  }
}

export async function openLearnScene(kind, canvas, initial, signal) {
  const [filename, buildScene] = scenes[kind]
  const [runtime, buffer] = await Promise.all([
    loadVtkRuntime('webgl'),
    filename && fetch(withBase('/learn/data/' + filename), { signal }).then(response => {
      if (!response.ok) throw new Error('Could not load ' + filename)
      return response.arrayBuffer()
    })
  ])
  signal.throwIfAborted()
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  const id = ++nextCanvas
  const path = filename && '/learn-' + id + '-' + filename
  let selector, win, interactor, observer, hasFile = false
  function dispose() {
    observer?.disconnect()
    try {
      interactor?.terminateApp()
      win?.finalize()
    } finally {
      if (selector) delete session.wasmModule.specialHTMLTargets[selector]
      if (hasFile) session.wasmModule.FS.unlink(path)
      session.dispose()
    }
  }
  try {
    selector = session.registerCanvas('!vtk-learn-' + id, canvas)
    if (buffer) {
      session.wasmModule.FS.writeFile(path, new Uint8Array(buffer))
      hasFile = true
    }
    win = vtk.vtkWebAssemblyOpenGLRenderWindow({ canvasSelector: selector })
    const renderer = vtk.vtkRenderer({ background: [0.06, 0.10, 0.15] })
    win.addRenderer(renderer)
    interactor = vtk.vtkWebAssemblyRenderWindowInteractor({
      canvasSelector: selector, renderWindow: win, expandCanvasToContainer: false, installHTMLResizeObserver: false
    })
    interactor.setInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
    const scene = buildScene(vtk, renderer, path, addMesh)
    function resize() {
      const { width, height } = canvas.getBoundingClientRect()
      win.setSize(Math.max(1, Math.round(width * devicePixelRatio)), Math.max(1, Math.round(height * devicePixelRatio)))
    }
    function resetCamera() {
      const camera = renderer.getActiveCamera()
      camera.setPosition(scene.position)
      camera.setFocalPoint(scene.center)
      camera.setViewUp([0, 0, 1])
      renderer.resetCamera(scene.bounds)
      win.render()
    }
    function update(settings) {
      const result = scene.update(settings)
      renderer.resetCameraClippingRange()
      win.render()
      return result
    }
    resize()
    const result = scene.update(initial)
    resetCamera()
    interactor.initialize()
    interactor.start()
    observer = new ResizeObserver(() => { resize(); win.render() })
    observer.observe(canvas)
    return { update, resetCamera, dispose, result }
  } catch (error) {
    dispose()
    throw error
  }
}
