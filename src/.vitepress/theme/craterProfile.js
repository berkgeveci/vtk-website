import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'

let nextCanvas = 0

export async function openCraterProfile(canvas, signal) {
  const [runtime, bytes] = await Promise.all([
    loadVtkRuntime('webgl'),
    fetch(withBase('/examples/st-helens-crater.vti'), { signal }).then(response => {
      if (!response.ok) throw new Error('Could not load the elevation grid')
      return response.arrayBuffer()
    })
  ])
  signal.throwIfAborted()
  const session = runtime.createStandaloneSession()
  const { vtk } = session
  let selector, renderWindow, observer
  function dispose() {
    observer?.disconnect()
    try {
      renderWindow?.finalize()
    } finally {
      if (selector) delete session.wasmModule.specialHTMLTargets[selector]
      session.dispose()
    }
  }

  try {
    const fs = session.wasmModule.FS
    const path = '/crater.vti'
    fs.writeFile(path, new Uint8Array(bytes))
    const reader = vtk.vtkXMLImageDataReader({ fileName: path })
    try {
      reader.update()
    } finally {
      fs.unlink(path)
    }
    const grid = reader.getOutput()
    if (!grid.getNumberOfPoints()) throw new Error('Empty elevation grid')
    const [west, east, south, , z] = grid.getBounds()
    const [first, last] = grid.getExtent()
    const line = vtk.vtkLineSource({ resolution: last - first })
    const probe = vtk.vtkProbeFilter()
    probe.setSourceData(grid)
    probe.setInputConnection(0, line.getOutputPort(0))

    selector = session.registerCanvas('!crater-chart-' + ++nextCanvas, canvas)
    renderWindow = vtk.vtkWebAssemblyOpenGLRenderWindow({ canvasSelector: selector })
    const renderer = vtk.vtkRenderer({ background: [0.063, 0.114, 0.145] })
    renderWindow.addRenderer(renderer)
    const plot = vtk.vtkXYPlotActor()
    plot.addDataSetInputConnection(probe.getOutputPort(0), 'Elevation', 0)
    plot.setXValuesToArcLength()
    plot.setXRange(0, east - west)
    plot.setYRange(1000, 2600)
    plot.setAdjustXLabels(0)
    plot.setAdjustYLabels(0)
    plot.setNumberOfXLabels(5)
    plot.setNumberOfYLabels(5)
    plot.setLabelFormat('{:.0f}')
    plot.setXTitle('Distance east (m)')
    plot.setYTitle('Elevation (m)')
    plot.setYTitlePositionToTop()
    plot.getPositionCoordinate().setValue(0.025, 0.035, 0)
    plot.getPosition2Coordinate().setValue(0.93, 0.89, 0)
    plot.getProperty().setColor(0.80, 0.86, 0.88)
    plot.setPlotColor(0, 1, 0.79, 0.39)
    for (const text of [plot.getAxisLabelTextProperty(), plot.getAxisTitleTextProperty()]) {
      text.italicOff()
      text.shadowOff()
    }
    const axes = [plot.getXAxisActor2D(), plot.getYAxisActor2D()]
    for (const axis of axes) axis.setLabelFactor(0.94)
    renderer.addViewProp(plot)

    function resize() {
      const { width, height } = canvas.getBoundingClientRect()
      const scale = window.devicePixelRatio
      renderWindow.setSize(Math.max(1, Math.round(width * scale)), Math.max(1, Math.round(height * scale)))
      for (const axis of axes) axis.setFontFactor(Math.min(2, 610 / width))
      plot.getProperty().setLineWidth(1.55 * scale)
    }
    function setNorth(meters) {
      line.setPoint1(west, south + meters, z)
      line.setPoint2(east, south + meters, z)
      probe.update()
      renderWindow.render()
      return probe.getOutput().getPointData().getScalars().getRange(0)
    }
    resize()
    observer = new ResizeObserver(() => {
      resize()
      renderWindow.render()
    })
    observer.observe(canvas)
    return { setNorth, dispose }
  } catch (error) {
    dispose()
    throw error
  }
}
