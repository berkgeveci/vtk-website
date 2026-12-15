<script setup>
import { withBase } from 'vitepress'
import LearnWasmExample from '../.vitepress/theme/LearnWasmExample.vue'
</script>

# Bend and twist a cantilever beam

The same beam can bend sideways or twist about its length. Its mesh stores a displacement vector at each vertex for each vibration mode. Compare two modes against the undeformed wireframe and watch what happens at the free end.

<LearnWasmExample kind="beam" image="/learn/figures/beam-vibration.webp" alt="Two views of one beam. The first bends away from its wireframe and the second twists about its length." />

**Try it in the browser.** Open the 3D view, switch between bending and twisting, and move the displacement scale through zero. At zero, the surface meets the reference wireframe. A negative scale shows the opposite phase of the same mode. VTK.wasm updates the vertex coordinates locally.

## Run it in Python

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and mesh together. Close the first view before running the second command. The XML file contains the geometry and all five displacement fields from the [original beam mesh](https://gitlab.kitware.com/vtk/vtk-examples/-/blob/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/plate.vtk). [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/beam-vibration-express.py')" download>Download beam-vibration-express.py</a> · <a :href="withBase('/learn/examples/beam-vibration.py')" download>Download beam-vibration.py</a> · <a :href="withBase('/learn/data/beam-modes.vtp')" download>Download beam-modes.vtp (29 KiB)</a>

::: code-group

```sh [VTK Express]
python beam-vibration-express.py
python beam-vibration-express.py --mode mode3 --scale 1.5
```

```sh [VTK pipeline]
python beam-vibration.py
python beam-vibration.py --mode mode3 --scale 1.5
```

:::

::: code-group

<<< @/public/learn/examples/express/beam-vibration-express.py{python} [VTK Express]

<<< @/public/learn/examples/beam-vibration.py{python} [VTK pipeline]

:::

## Read the free end

`vtkWarpVector` takes its named vector field from `input_arrays` and calculates **original position + scale × displacement**. The wireframe and warped surface share the same input coordinates. The scale exaggerates the deformation for display.

The free end is the face at the largest *z*. At scale 1.5, mode 1 moves the entire face about **+1.50** in *y*. In mode 3 its displacements span **−1.49 to +1.50**. Those opposite signs reveal the twist even without the picture. The browser applies the same formula using the compiled VTK array calculator. [VTK Examples plate vibration](https://examples.vtk.org/site/PythonicAPI/VisualizationAlgorithms/PlateVibration/)

The December 6, 2026 nightly wheel lacks the warp filter’s named `vectors` constructor property. The browser example runs independently of the installed Python wheel.
