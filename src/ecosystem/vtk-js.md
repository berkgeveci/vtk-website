# vtk.js

[vtk.js](https://kitware.github.io/vtk-js/) is a JavaScript library for scientific visualization in the browser. It reimplements a subset of VTK in JavaScript, following VTK’s pipeline of sources, filters, mappers and actors, so a VTK user recognizes the structure. It installs from npm, loads quickly and renders on the client with no server.

[vtk.js website](https://kitware.github.io/vtk-js/) · [vtk.js on GitHub](https://github.com/Kitware/vtk-js) · [Examples](https://kitware.github.io/vtk-js/examples/)

## What it is used for

- **Medical viewers.** [VolView](https://kitware.github.io/VolView/) uses vtk.js to render volumes and linked image slices in the browser.
- **Volume and surface rendering** with GPU-accelerated volume ray casting, widgets for slicing and measuring, and readers for VTK, STL, OBJ and other formats.
- **Client-side rendering for trame.** [trame](/ecosystem/trame) can send a Python application’s scene to the browser and draw it with vtk.js.

vtk.js and [VTK.wasm](https://kitware.github.io/vtk-wasm/) solve related problems differently. vtk.js is a JavaScript library with its own implementation. VTK.wasm compiles VTK’s C++ code itself, so it runs the full set of VTK readers and filters it was built with.

```bash
npm install @kitware/vtk.js
```

[Display a scene with vtk.js](/getting-started/javascript)
