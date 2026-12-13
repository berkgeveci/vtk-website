<script setup>
import { withBase } from 'vitepress'
import LearnWasmExample from '../.vitepress/theme/LearnWasmExample.vue'
</script>

# See stress beneath a point load

A single stress value tells you how much a material is loaded at a point. A stress tensor also tells you the directions in which it is loaded. Slice a three-dimensional field and draw a small ellipsoid at each sample. The cone marks the applied load at the center of the top face.

<LearnWasmExample kind="stress" image="/learn/figures/point-load-tensors.webp" alt="Two slices through the point-load field. The ellipsoids change orientation and size as the slice moves away from the load." />

**Try it in the browser.** Open the 3D view at slice 3 and rotate it to look across the ellipsoids. Move to slice 0 at the edge of the grid. Compare the maximum effective stress printed beneath the view. Slices 3 and 4 flank the load symmetrically. The browser reads the same generated tensor field and recomputes the glyphs with VTK.wasm as you move.

## Run it in Python

Both downloads use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

The script generates an 8 × 8 × 8 field in memory. Close the first view before running the second command. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/point-load-tensors-express.py')" download>Download point-load-tensors-express.py</a> · <a :href="withBase('/learn/examples/point-load-tensors.py')" download>Download point-load-tensors.py</a>

::: code-group

```sh [VTK Express]
python point-load-tensors-express.py
python point-load-tensors-express.py --slice 0
```

```sh [VTK pipeline]
python point-load-tensors.py
python point-load-tensors.py --slice 0
```

:::

::: code-group

<<< @/public/learn/examples/express/point-load-tensors-express.py{python} [VTK Express]

<<< @/public/learn/examples/point-load-tensors.py{python} [VTK pipeline]

:::

## Read the ellipsoids

`vtkImageDataGeometryFilter` holds the *x* index fixed and passes all eight *y* and *z* samples. Each of the **64 points** carries a symmetric stress tensor. `vtkTensorGlyph` orients a sphere along the tensor’s principal directions and scales its axes by the magnitudes of the principal stresses. An elongated glyph shows one direction dominates. The shape alone cannot distinguish tension from compression.

The fixed display scale and cap keep neighboring glyphs legible. Read the effective stress directly from the slice’s scalar field for a numerical comparison. Its maximum falls from **2.547** on slice 3 to **0.102** on slice 0. [VTK Examples tensor ellipsoids](https://examples.vtk.org/site/PythonicAPI/VisualizationAlgorithms/TensorEllipsoids/)
