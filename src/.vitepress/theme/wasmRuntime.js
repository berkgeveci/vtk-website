const loaderUrl = 'https://unpkg.com/@kitware/vtk-wasm@3.0.6/dist/esm/index.mjs'
const runtimeUrl = 'https://rawcdn.githack.com/Kitware/vtk-wasm/1351c7573395e5f0c84fcd238b7d6e810e5b581e/latest/vtk-wasm32-emscripten.tar.gz'

export async function loadVtkRuntime(rendering) {
  const { loadAsync } = await import(/* @vite-ignore */ loaderUrl)
  return loadAsync({ url: runtimeUrl, rendering, exec: rendering === 'webgpu' ? 'async' : 'sync' })
}
