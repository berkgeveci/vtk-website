import { loadAsync } from 'https://unpkg.com/@kitware/vtk-wasm@3.0.6/dist/esm/index.mjs'

async function drawCone(canvas) {
  const runtime = await loadAsync({
    url: 'https://rawcdn.githack.com/Kitware/vtk-wasm/1351c7573395e5f0c84fcd238b7d6e810e5b581e/latest/vtk-wasm32-emscripten.tar.gz',
    rendering: 'webgpu',
    exec: 'async'
  })
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  const canvasSelector = session.registerCanvas('!cone', canvas)
  const hardwareWindow = vtk.vtkWebAssemblyHardwareWindow({ canvasSelector })
  const renderWindow = vtk.vtkWebGPURenderWindow({ hardwareWindow })
  const renderer = vtk.vtkWebGPURenderer({ background: [0.2, 0.3, 0.4] })
  await renderWindow.addRenderer(renderer)
  await renderWindow.setSize(canvas.width, canvas.height)

  const cone = vtk.vtkConeSource({ resolution: 8 })
  const mapper = vtk.vtkWebGPUPolyDataMapper()
  await mapper.setInputConnection(await cone.getOutputPort())
  const actor = vtk.vtkWebGPUActor({ mapper })
  await renderer.addActor(actor)
  await renderer.resetCamera()
  await renderWindow.render()

  const interactor = vtk.vtkWebAssemblyRenderWindowInteractor({ canvasSelector, renderWindow })
  await interactor.setInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
  interactor.start()
}

const status = document.querySelector('#status')
try {
  await drawCone(document.querySelector('#cone'))
  status.textContent = 'Drag the cone to rotate it.'
} catch (error) {
  status.textContent = 'Could not start the WebGPU example. ' + error.message
}
