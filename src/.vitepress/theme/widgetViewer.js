import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'

const datasets = {
  plane: ['knee-scan.vti'],
  box: ['engine-casing.vtp', 'engine-passages.vtp']
}

let nextViewerId = 0

export async function loadWidgetExample(kind, signal) {
  const [runtime, meshes] = await Promise.all([
    loadVtkRuntime('webgl'),
    Promise.all(datasets[kind].map(async (name) => {
      const response = await fetch(withBase('/whats-new/' + name), { signal })
      if (!response.ok) throw new Error('Could not load ' + name)
      return new Uint8Array(await response.arrayBuffer())
    }))
  ])
  return { runtime, kind, meshes }
}

function readDataset(session, reader, path, bytes) {
  const fs = session.wasmModule.FS
  fs.writeFile(path, bytes)
  try {
    reader.setFileName(path)
    reader.update()
    const data = reader.getOutput()
    if (!data.getNumberOfPoints()) throw new Error('Empty data for ' + path)
    return data
  } finally {
    fs.unlink(path)
  }
}

function planeExample(session, renderer, interactor, [bytes]) {
  const { vtk } = session
  const scan = readDataset(session, vtk.vtkXMLImageDataReader(), '/scan.vti', bytes)
  const bounds = scan.getBounds()
  const center = scan.getCenter()
  const representation = vtk.vtkImplicitPlaneRepresentation({
    placeFactor: 1,
    drawPlane: false,
    scaleEnabled: false
  })
  representation.setHandleColor(0.96, 0.75, 0.30)
  representation.setEdgeColor(0.34, 0.79, 0.85)
  const widget = vtk.vtkImplicitPlaneWidget2({ interactor })
  widget.setRepresentation(representation)
  const mapper = vtk.vtkImageResliceMapper({ slicePlane: representation.getUnderlyingPlane() })
  mapper.setInputData(scan)
  const slice = vtk.vtkImageSlice({ mapper })
  slice.getProperty().setColorWindow(145)
  slice.getProperty().setColorLevel(80)
  renderer.addViewProp(slice)

  function resetWidget() {
    representation.placeWidget(bounds)
    representation.setOrigin(center)
    representation.setNormal([1, 0, 0])
  }

  return { widget, bounds, center, offset: [340, -380, 155], resetWidget }
}

function boxExample(session, renderer, interactor, meshes) {
  const { vtk } = session
  const representation = vtk.vtkBoxRepresentation({ placeFactor: 1 })
  representation.setForegroundColor(0.34, 0.79, 0.85)
  representation.setInteractionColor(0.96, 0.75, 0.30)
  representation.getHandleProperty().setColor(0.96, 0.75, 0.30)
  const widget = vtk.vtkBoxWidget2({ interactor })
  widget.setRepresentation(representation)
  const planes = Array.from({ length: 6 }, (_, index) => representation.getUnderlyingPlane(index))

  const colors = [[0.43, 0.57, 0.72], [0.91, 0.71, 0.34]]
  const surfaces = meshes.map((bytes, index) => {
    const surface = readDataset(session, vtk.vtkXMLPolyDataReader(), '/engine-' + index + '.vtp', bytes)
    const mapper = vtk.vtkPolyDataMapper({ scalarVisibility: false })
    mapper.setInputData(surface)
    for (const plane of planes) mapper.addClippingPlane(plane)
    const actor = vtk.vtkActor({ mapper })
    actor.getProperty().setColor(colors[index])
    renderer.addActor(actor)
    return surface
  })

  const bounds = surfaces[0].getBounds()
  const center = surfaces[0].getCenter()
  const crop = [...bounds]
  crop[2] += 0.28 * (bounds[3] - bounds[2])

  function resetWidget() {
    representation.placeWidget(crop)
  }

  return { widget, bounds, center, offset: [325, -480, 310], resetWidget }
}

export function showWidgetExample({ runtime, kind, meshes }, canvas) {
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  let selector, renderWindow, interactor, widget, resizeObserver

  function dispose() {
    resizeObserver?.disconnect()
    try {
      widget?.off()
      interactor?.terminateApp()
      renderWindow?.finalize()
    } finally {
      if (selector) delete session.wasmModule.specialHTMLTargets[selector]
      session.dispose()
    }
  }

  try {
    selector = session.registerCanvas('!vtk-widget-' + ++nextViewerId, canvas)
    renderWindow = vtk.vtkWebAssemblyOpenGLRenderWindow({ canvasSelector: selector })
    const renderer = vtk.vtkRenderer({ background: [0.045, 0.065, 0.09] })
    renderWindow.addRenderer(renderer)
    interactor = vtk.vtkWebAssemblyRenderWindowInteractor({
      canvasSelector: selector,
      renderWindow,
      expandCanvasToContainer: false,
      installHTMLResizeObserver: false
    })
    interactor.setInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
    const example = kind === 'plane' ? planeExample : boxExample
    const scene = example(session, renderer, interactor, meshes)
    widget = scene.widget
    const representation = widget.getRepresentation()
    const camera = renderer.getActiveCamera()

    function reset() {
      scene.resetWidget()
      camera.setFocalPoint(scene.center)
      camera.setPosition(scene.center.map((value, index) => value + scene.offset[index]))
      camera.setViewUp([0, 0, 1])
      camera.parallelProjectionOn()
      renderer.resetCamera(scene.bounds)
      renderWindow.render()
    }

    function resizeCanvas() {
      const { width, height } = canvas.getBoundingClientRect()
      const dpr = window.devicePixelRatio
      representation.setHandleSize(9 * dpr)
      renderWindow.setSize(
        Math.max(1, Math.round(width * dpr)),
        Math.max(1, Math.round(height * dpr))
      )
    }

    resizeCanvas()
    reset()
    interactor.initialize()
    widget.setDefaultRenderer(renderer)
    widget.on()
    renderWindow.render()
    interactor.start()
    resizeObserver = new ResizeObserver(() => {
      resizeCanvas()
      renderWindow.render()
    })
    resizeObserver.observe(canvas)
    return { reset, dispose }
  } catch (error) {
    dispose()
    throw error
  }
}
