import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'

const surfaces = [
  { name: 'engine-casing.vtp', color: [0.58, 0.32, 0.78], opacity: 0.36 },
  { name: 'engine-passages.vtp', color: [0.72, 0.85, 0.50], opacity: 0.76 }
]
let nextViewerId = 0

export async function loadEngine(signal) {
  const [runtime, meshes] = await Promise.all([
    loadVtkRuntime('webgpu'),
    Promise.all(surfaces.map(async ({ name }) => {
      const response = await fetch(withBase('/whats-new/' + name), { signal })
      if (!response.ok) throw new Error('Could not load ' + name)
      return new Uint8Array(await response.arrayBuffer())
    }))
  ])
  return { runtime, meshes }
}

export async function showEngine({ runtime, meshes }, canvas, signal) {
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  let interactor
  let renderWindow
  let canvasSelector
  let pendingReset = Promise.resolve()
  let disposed = false

  async function dispose() {
    if (disposed) return
    disposed = true
    try {
      await interactor?.terminateApp()
      await pendingReset
      // The pinned bundle does not mark Finalize as suspending in its schema.
      if (renderWindow) await session.native.invokeAsync(renderWindow.$id, 'Finalize', [])
    } finally {
      if (canvasSelector) delete session.wasmModule.specialHTMLTargets[canvasSelector]
      session.dispose()
    }
  }

  try {
    const viewerId = 'vtk-engine-' + ++nextViewerId
    canvasSelector = session.registerCanvas('!' + viewerId, canvas)
    const hardwareWindow = vtk.vtkWebAssemblyHardwareWindow({ canvasSelector })
    renderWindow = vtk.vtkWebGPURenderWindow({ hardwareWindow })
    const renderer = vtk.vtkWebGPURenderer({
      background: [0.06, 0.085, 0.12],
      useDeepFramebufferTransparency: true
    })
    await renderWindow.addRenderer(renderer)
    await renderWindow.setSize(canvas.width, canvas.height)

    const files = session.wasmModule.FS
    for (const [index, { name, color, opacity }] of surfaces.entries()) {
      signal.throwIfAborted()
      const path = '/' + viewerId + '-' + name
      files.writeFile(path, meshes[index])
      try {
        const reader = vtk.vtkXMLPolyDataReader({ fileName: path })
        await reader.update()
        const data = await reader.getOutput()
        if (!(await data.getNumberOfCells())) throw new Error('Empty engine mesh')
        const mapper = vtk.vtkWebGPUPolyDataMapper({ scalarVisibility: false })
        await mapper.setInputData(data)
        const actor = vtk.vtkWebGPUActor({ mapper })
        const property = await actor.getProperty()
        await property.setColor(color)
        await property.setOpacity(opacity)
        await property.setInterpolationToPhong()
        await renderer.addActor(actor)
      } finally {
        files.unlink(path)
      }
    }

    const camera = await renderer.getActiveCamera()
    function reset() {
      const draw = pendingReset.then(async () => {
        if (disposed) return
        await camera.setPosition([490, -510, 350])
        await camera.setFocalPoint([127, 127, 63])
        await camera.setViewUp([0, 0, 1])
        await renderer.resetCamera()
        await renderWindow.render()
      })
      pendingReset = draw.catch(() => {})
      return draw
    }
    await reset()
    signal.throwIfAborted()

    interactor = vtk.vtkWebAssemblyRenderWindowInteractor({ canvasSelector, renderWindow })
    await interactor.setInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
    interactor.start()

    return { reset, dispose }
  } catch (error) {
    await dispose().catch(() => {})
    throw error
  }
}
