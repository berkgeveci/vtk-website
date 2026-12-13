import { withBase } from 'vitepress'
import { loadVtkRuntime } from './wasmRuntime'

async function dataFile(name, signal) {
  const response = await fetch(withBase('/learn/data/' + name), { signal })
  if (!response.ok) throw new Error('Could not load ' + name)
  return response
}

function drawing(canvas) {
  const width = canvas.clientWidth, height = canvas.clientHeight
  const ratio = window.devicePixelRatio || 1
  canvas.width = Math.round(width * ratio)
  canvas.height = Math.round(height * ratio)
  const ctx = canvas.getContext('2d')
  ctx.scale(ratio, ratio)
  ctx.fillStyle = '#0f1a26'
  ctx.fillRect(0, 0, width, height)
  ctx.font = '13px system-ui'
  ctx.textAlign = 'center'
  return { ctx, width, height }
}

export async function openCars(canvas, signal) {
  const [runtime, { rows }] = await Promise.all([
    loadVtkRuntime('webgl'), dataFile('cars.json', signal).then(r => r.json())
  ])
  signal.throwIfAborted()
  const session = runtime.createStandaloneSession()
  try {
    const { vtk } = session
    const points = vtk.vtkPoints()
    rows.forEach(([, mpg, weight], id) => points.insertNextPoint([mpg, weight, id]))
    const mesh = vtk.vtkPolyData()
    mesh.setPoints(points)
    const margin = vtk.vtkArrayCalculator({ resultArrayName: 'Margin' })
    margin.setInputDataObject(mesh)
    margin.addCoordinateScalarVariable('mpg', 0)
    margin.addCoordinateScalarVariable('weight', 1)
    const select = vtk.vtkThresholdPoints({ lowerThreshold: 0, upperThreshold: 1e6, thresholdFunction: 0 })
    const limits = [1, 2, 3, 4].map(i => {
      const values = rows.map(row => row[i])
      return [Math.min(...values), Math.max(...values)]
    })
    let selected = []
    function draw() {
      const { ctx, width, height } = drawing(canvas)
      const margin = Math.min(56, width * 0.13)
      const xs = limits.map((_, i) => margin + (width - 2 * margin) * i / 3)
      const top = 60, bottom = height - 38
      function line(row) {
        ctx.beginPath()
        limits.forEach(([lo, hi], j) => {
          const y = bottom - (bottom - top) * (row[j + 1] - lo) / (hi - lo)
          if (j) ctx.lineTo(xs[j], y)
          else ctx.moveTo(xs[j], y)
        })
        ctx.stroke()
      }
      ctx.strokeStyle = 'rgba(145,177,196,.15)'
      rows.forEach(line)
      ctx.strokeStyle = 'rgba(255,165,79,.78)'
      selected.forEach(line)
      ctx.fillStyle = '#e9f1f3'
      limits.forEach(([lo, hi], i) => {
        ctx.fillText(['MPG', 'Weight (lb)', '0–60 (s)', 'Cylinders'][i], xs[i], 20)
        ctx.fillText(hi, xs[i], top - 10)
        ctx.fillText(lo, xs[i], bottom + 23)
        ctx.fillRect(xs[i], top, 1, bottom - top)
      })
    }
    return {
      draw, dispose: () => session.dispose(),
      update({ mpg, weight }) {
        margin.setFunction(`min(mpg - ${mpg}, ${weight} - weight)`)
        margin.update()
        select.setInputData(margin.getPolyDataOutput())
        select.update()
        const result = select.getOutput()
        selected = Array.from({ length: result.getNumberOfPoints() }, (_, i) => rows[result.getPoint(i)[2]])
        draw()
        return { text: `${selected.length} of ${rows.length} cars`, names: selected.map(row => row[0]) }
      }
    }
  } catch (error) { session.dispose(); throw error }
}

export async function openSpectrum(canvas, signal) {
  const [module, blob] = await Promise.all([
    import(/* @vite-ignore */ withBase('/learn/wasm/spectrum.mjs')).then(m => m.default()),
    dataFile('masonry.png', signal).then(r => r.blob())
  ])
  signal.throwIfAborted()
  const bitmap = await createImageBitmap(blob)
  const w = bitmap.width, h = bitmap.height
  const frame = document.createElement('canvas')
  frame.width = w
  frame.height = h
  const image = frame.getContext('2d')
  image.drawImage(bitmap, 0, 0)
  bitmap.close()
  signal.throwIfAborted()
  const pixels = image.getImageData(0, 0, w, h)
  const count = w * h, bins = w / 2 + 1
  const original = module._malloc(count), output = module._malloc(count), amplitudes = module._malloc(8 * bins)
  const dispose = () => { for (const p of [original, output, amplitudes]) module._free(p) }
  if (!original || !output || !amplitudes) { dispose(); throw new Error('Insufficient memory for image') }
  for (let i = 0; i < count; i++) module.HEAPU8[original + i] = pixels.data[4 * i]
  let notch = 0
  function draw() {
    const { ctx, width, height } = drawing(canvas)
    const scale = Math.min(width / w, (height - 95) / h)
    ctx.drawImage(frame, (width - w * scale) / 2, 0, w * scale, h * scale)
    const top = h * scale + 6, bottom = height - 22
    const power = module.HEAPF64.subarray(amplitudes / 8, amplitudes / 8 + bins)
    const extent = 150, x = k => width / 2 + k * (width - 22) / (2 * extent)
    ctx.strokeStyle = '#79d6dd'
    ctx.beginPath()
    for (let k = -extent; k <= extent; k++) {
      const y = bottom - Math.min(1, Math.log1p(power[Math.abs(k)]) / Math.log(31)) * (bottom - top)
      if (k === -extent) ctx.moveTo(x(k), y)
      else ctx.lineTo(x(k), y)
    }
    ctx.stroke()
    if (notch) {
      ctx.fillStyle = '#ffab5b'
      for (const k of [-notch, notch]) ctx.fillRect(x(k) - 1, top, 2, bottom - top)
    }
    ctx.fillStyle = '#e9f1f3'
    ctx.fillText('−150', x(-extent) + 12, height - 5)
    ctx.fillText('Horizontal frequency (cycles across image)', width / 2, height - 5)
    ctx.fillText('+150', x(extent) - 12, height - 5)
  }
  return {
    dispose, draw,
    update(settings) {
      notch = settings.notch
      const error = module._filterStripes(original, w, h, settings.period, notch, output, amplitudes)
      for (let i = 0; i < count; i++) {
        const v = module.HEAPU8[output + i]
        pixels.data[4 * i] = pixels.data[4 * i + 1] = pixels.data[4 * i + 2] = v
      }
      image.putImageData(pixels, 0, 0)
      draw()
      return { text: `Stripe peaks at ±${w / settings.period} cycles · RMS error ${error.toFixed(3)}` }
    }
  }
}
