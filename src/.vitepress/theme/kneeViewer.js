import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'

let nextViewerId = 0

export async function loadKnee(signal) {
  const [runtime, bytes] = await Promise.all([
    loadVtkRuntime('webgl'),
    fetch(withBase('/whats-new/knee-scan.vti'), { signal }).then(async response => {
      if (!response.ok) throw new Error('Could not load the knee scan')
      return new Uint8Array(await response.arrayBuffer())
    })
  ])
  return { runtime, bytes }
}

export function showKnee({ runtime, bytes }, volumeCanvas, sliceCanvas) {
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  const id = 'vtk-knee-' + ++nextViewerId
  const files = session.wasmModule.FS
  const windows = []
  let interactor

  function createView(canvas, name, background) {
    const selector = session.registerCanvas('!' + id + '-' + name, canvas)
    const window = vtk.vtkWebAssemblyOpenGLRenderWindow({ canvasSelector: selector })
    windows.push({ window, selector })
    const renderer = vtk.vtkRenderer({ background })
    window.addRenderer(renderer)
    window.setSize(canvas.width, canvas.height)
    return { window, renderer, selector }
  }

  function dispose() {
    try {
      interactor?.terminateApp()
      for (const { window, selector } of windows) {
        window.finalize()
        delete session.wasmModule.specialHTMLTargets[selector]
      }
    } finally {
      session.dispose()
    }
  }

  try {
    const path = '/' + id + '.vti'
    files.writeFile(path, bytes)
    const reader = vtk.vtkXMLImageDataReader({ fileName: path })
    try {
      reader.update()
    } finally {
      files.unlink(path)
    }
    const scan = reader.getOutput()
    if (!scan.getNumberOfPoints()) throw new Error('Empty knee scan')
    const [first, last, ymin, ymax, zmin, zmax] = scan.getExtent()
    const [ox] = scan.getOrigin()
    const [dx] = scan.getSpacing()
    const [cx, cy, cz] = scan.getCenter()
    const initial = Math.round((first + last) / 2)

    const volumeView = createView(volumeCanvas, 'volume', [0.045, 0.065, 0.09])
    const mapper = vtk.vtkGPUVolumeRayCastMapper()
    mapper.setInputData(scan)
    const plane = vtk.vtkPlane({ normal: [-1, 0, 0] })
    mapper.addClippingPlane(plane)

    const color = vtk.vtkColorTransferFunction()
    const opacity = vtk.vtkPiecewiseFunction()
    for (const [value, r, g, b, a] of [
      [0,   0.00, 0.00, 0.00, 0],
      [45,  0.25, 0.13, 0.12, 0],
      [56,  0.65, 0.32, 0.19, 0.001],
      [68,  0.87, 0.58, 0.38, 0.014],
      [77,  1.00, 0.79, 0.58, 0.08],
      [92,  1.00, 0.87, 0.72, 0.29],
      [130, 1.00, 0.96, 0.89, 0.72],
      [174, 1.00, 1.00, 1.00, 1]
    ]) {
      color.addRGBPoint(value, r, g, b)
      opacity.addPoint(value, a)
    }
    const property = vtk.vtkVolumeProperty()
    property.setColor(color)
    property.setScalarOpacity(opacity)
    property.setInterpolationTypeToLinear()
    property.setShade(1)
    property.setAmbient(0.25)
    property.setDiffuse(0.8)
    property.setSpecular(0.16)
    volumeView.renderer.addVolume(vtk.vtkVolume({ mapper, property }))

    const sliceView = createView(sliceCanvas, 'slice', [0.022, 0.032, 0.046])
    const image = vtk.vtkImageActor()
    image.setInputData(scan)
    const imageProperty = image.getProperty()
    imageProperty.setColorWindow(145)
    imageProperty.setColorLevel(80)
    sliceView.renderer.addActor(image)
    const sliceCamera = sliceView.renderer.getActiveCamera()
    sliceCamera.setParallelProjection(1)
    sliceCamera.setParallelScale(109)
    sliceCamera.setViewUp([0, 0, 1])

    function setSlice(index, cutaway) {
      const x = ox + index * dx
      const clipped = mapper.getNumberOfClippingPlanes() > 0
      if (cutaway) {
        if (!clipped) mapper.addClippingPlane(plane)
        plane.setOrigin([x, cy, cz])
        volumeView.window.render()
      } else if (clipped) {
        mapper.removeAllClippingPlanes()
        volumeView.window.render()
      }

      image.setDisplayExtent(index, index, ymin, ymax, zmin, zmax)
      sliceCamera.setPosition([x + 400, cy, cz])
      sliceCamera.setFocalPoint([x, cy, cz])
      sliceView.renderer.resetCameraClippingRange()
      sliceView.window.render()
    }

    function resetView() {
      const camera = volumeView.renderer.getActiveCamera()
      camera.setPosition([cx + 325, cy - 270, cz + 75])
      camera.setFocalPoint([cx, cy, cz])
      camera.setViewUp([0, 0, 1])
      camera.setParallelProjection(1)
      camera.setParallelScale(113)
      volumeView.renderer.resetCameraClippingRange()
      volumeView.window.render()
    }

    resetView()
    setSlice(initial, true)
    interactor = vtk.vtkWebAssemblyRenderWindowInteractor({
      canvasSelector: volumeView.selector,
      renderWindow: volumeView.window,
      expandCanvasToContainer: false
    })
    interactor.setInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
    interactor.start()
    return { first, last, initial, setSlice, resetView, dispose }
  } catch (error) {
    try { dispose() } catch (cleanupError) {
      console.warn('Could not release the knee viewer', cleanupError)
    }
    throw error
  }
}
