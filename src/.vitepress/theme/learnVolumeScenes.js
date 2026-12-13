export function tissueScene(vtk, renderer, path, addMesh) {
  const reader = vtk.vtkXMLImageDataReader({ fileName: path })
  reader.update()
  const scan = reader.getOutput()
  const skin = vtk.vtkFlyingEdges3D()
  skin.setValue(0, 500)
  skin.setInputData(scan)
  skin.update()
  const distance = vtk.vtkArrayCalculator({ resultArrayName: 'SquaredDistance' })
  distance.setInputDataObject(skin.getOutput())
  for (const [i, name] of ['x', 'y', 'z'].entries()) distance.addCoordinateScalarVariable(name, i)
  const cut = vtk.vtkClipPolyData({ value: 50 ** 2 })
  const sphere = vtk.vtkSphereSource({ radius: 50, thetaResolution: 101, phiResolution: 201 })
  const probe = vtk.vtkProbeFilter()
  probe.setSourceData(scan)
  const lens = vtk.vtkClipPolyData({ value: 500 })
  const exterior = addMesh(vtk, renderer, skin.getOutput(), [0.86, 0.74, 0.62])
  const interior = addMesh(vtk, renderer, vtk.vtkPolyData(), [1, 1, 1])
  const shades = vtk.vtkColorTransferFunction()
  for (const [v, gray] of [[500, 0.18], [1100, 0.5], [1500, 0.83], [2350, 1]]) {
    shades.addRGBPoint(v, gray, gray, gray)
  }
  interior.getProperty().setLighting(false)
  interior.getMapper().setLookupTable(shades)
  interior.getMapper().setScalarRange([500, 2350])
  interior.getMapper().setScalarVisibility(1)
  return {
    center: scan.getCenter(), position: [155, -400, 145], bounds: skin.getOutput().getBounds(),
    update({ position }) {
      const cx = -73 - 32 * position / 100, cz = -15 - 33 * position / 100
      distance.setFunction(`(x+${-cx})^2 + (y-52)^2 + (z+${-cz})^2`)
      distance.update()
      cut.setInputData(distance.getPolyDataOutput())
      cut.update()
      exterior.getMapper().setInputData(cut.getOutput())
      sphere.setCenter([cx, 52, cz])
      sphere.update()
      probe.setInputData(sphere.getOutput())
      probe.update()
      lens.setInputData(probe.getPolyDataOutput())
      lens.update()
      interior.getMapper().setInputData(lens.getOutput())
      return `${cut.getOutput().getNumberOfPolys().toLocaleString('en-US')} exterior triangles · ${lens.getOutput().getNumberOfPolys().toLocaleString('en-US')} lens triangles`
    }
  }
}

export function lorenzScene(vtk, renderer, path, addMesh) {
  const reader = vtk.vtkXMLPolyDataReader({ fileName: path })
  reader.update()
  const track = reader.getOutput()
  const dimensions = [72, 90, 81], origin = [-24, -30, 0], step = 2 / 3
  const visits = new Uint16Array(dimensions.reduce((a, b) => a * b))
  const n = track.getNumberOfPoints()
  for (let i = 0; i < n; i++) {
    const [x, y, z] = track.getPoint(i).map((v, j) => Math.floor((v - origin[j]) / step))
    visits[x + 72 * (y + 90 * z)]++
  }
  const grid = vtk.vtkImageData()
  grid.setDimensions(...dimensions)
  grid.setSpacing([step, step, step])
  grid.setOrigin(origin.map(v => v + step / 2))
  const counts = vtk.vtkFloatArray({ name: 'Visits' })
  counts.setNumberOfTuples(visits.length)
  counts.fill(0)
  let occupied = 0
  visits.forEach((v, i) => { if (v) { counts.setValue(i, v); occupied++ } })
  grid.getPointData().setScalars(counts)
  const contour = vtk.vtkFlyingEdges3D()
  contour.setInputData(grid)
  const surface = addMesh(vtk, renderer, vtk.vtkPolyData(), [0.95, 0.70, 0.38])
  const line = addMesh(vtk, renderer, track, [0.31, 0.84, 0.90])
  line.getProperty().setLighting(false)
  return {
    center: [0, 0, 24], position: [2, -131, 30], bounds: track.getBounds(),
    update({ visits, showPath }) {
      contour.setValue(0, visits - 0.5)
      contour.update()
      surface.getMapper().setInputData(contour.getOutput())
      line.setVisibility(Number(showPath))
      return `${n.toLocaleString('en-US')} samples · ${occupied.toLocaleString('en-US')} occupied bins · ${contour.getOutput().getNumberOfPolys().toLocaleString('en-US')} triangles`
    }
  }
}
