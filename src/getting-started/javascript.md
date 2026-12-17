# Getting Started with JavaScript

Bring VTK visualization to the web browser. There are two ways in: vtk.js, a JavaScript implementation of VTK, and VTK.wasm, which compiles VTK’s own C++ code to WebAssembly.

## vtk.js

vtk.js is a JavaScript implementation of VTK for client-side rendering in the browser.

### Installation

```bash
npm install @kitware/vtk.js
```

### Quick Example

```javascript
import '@kitware/vtk.js/Rendering/Profiles/Geometry';
import vtkFullScreenRenderWindow from '@kitware/vtk.js/Rendering/Misc/FullScreenRenderWindow';
import vtkSphereSource from '@kitware/vtk.js/Filters/Sources/SphereSource';
import vtkMapper from '@kitware/vtk.js/Rendering/Core/Mapper';
import vtkActor from '@kitware/vtk.js/Rendering/Core/Actor';

const fullScreenRenderer = vtkFullScreenRenderWindow.newInstance();
const renderer = fullScreenRenderer.getRenderer();

const sphere = vtkSphereSource.newInstance();
const mapper = vtkMapper.newInstance();
mapper.setInputConnection(sphere.getOutputPort());

const actor = vtkActor.newInstance();
actor.setMapper(mapper);

renderer.addActor(actor);
renderer.resetCamera();
fullScreenRenderer.getRenderWindow().render();
```

## WebAssembly (WASM)

VTK.wasm runs VTK’s C++ readers, filters and renderers in the browser, so a pipeline doesn’t have to be rewritten in JavaScript to reach the web. Load it from the `@kitware/vtk-wasm` package, then either render entirely in the browser with a standalone session, or let a server such as a trame application send the scene and have the browser draw it with a remote session. It draws with WebGL by default, or with WebGPU in browsers that support it.

The live scenes in the [WebGPU gallery](/gallery/webgpu) run this way. [Load VTK.wasm](https://kitware.github.io/vtk-wasm/guide/js/loading.html) · [VTK.wasm documentation](https://kitware.github.io/vtk-wasm/)

## Next Steps

- [vtk.js documentation](https://kitware.github.io/vtk-js/)
- [vtk.js examples](https://kitware.github.io/vtk-js/examples/)
- [VTK.wasm guide](https://kitware.github.io/vtk-wasm/guide/js/loading.html)
- [Trame](/ecosystem/trame) for Python-based web applications
