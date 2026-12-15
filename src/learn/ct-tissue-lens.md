<script setup>
import { withBase } from 'vitepress'
import LearnWasmExample from '../.vitepress/theme/LearnWasmExample.vue'
</script>

# Move a tissue lens through a head CT

A cutaway needs two surfaces. The tan exterior shows where the scan crosses intensity 500. The grayscale wall shows the original voxel intensities sampled on a sphere inside the head. Both use the same center and 50 mm radius.

<LearnWasmExample kind="tissue" image="/learn/figures/ct-tissue-lens.webp" alt="Two views of the same head scan with a spherical opening at different positions." />

**Try it in the browser.** Release the lens-position slider at 100%. The opening moves 32 mm in *x* and 33 mm in *z*, in the physical coordinates of the scan. Rotate the head to look into the opening. At the first position the lens contains **13,610 triangles**. At the other end it contains **21,476**.

## Run it in Python

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and data in the same directory. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/ct-tissue-lens-express.py')" download>Download ct-tissue-lens-express.py</a> · <a :href="withBase('/learn/examples/ct-tissue-lens.py')" download>Download ct-tissue-lens.py</a> · <a :href="withBase('/learn/data/head-ct.vti')" download>Download head-ct.vti (6.3 MiB)</a>

::: code-group

```sh [VTK Express]
python ct-tissue-lens-express.py
python ct-tissue-lens-express.py --position 100
```

```sh [VTK pipeline]
python ct-tissue-lens.py
python ct-tissue-lens.py --position 100
```

:::

::: code-group

<<< @/public/learn/examples/express/ct-tissue-lens-express.py{python} [VTK Express]

<<< @/public/learn/examples/ct-tissue-lens.py{python} [VTK pipeline]

:::

## Why clip twice?

The first clip removes the part of the exterior inside the sphere. The probe then interpolates the CT values at points on a matching spherical mesh. The second clip keeps only the part of that mesh with intensity above 500. Where the sphere crosses air, the wall stays open. The browser evaluates the squared distance to the lens center to make the same cut as Python’s implicit sphere.

The download preserves the direction matrix, origin and spacing of the 256 × 256 × 94 scan. [Source scan](https://gitlab.kitware.com/vtk/vtk-examples/-/blob/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/FullHead.mhd) · [VTK Examples tissue lens](https://examples.vtk.org/site/PythonicAPI/Medical/TissueLens/)

The December 6, 2026 public nightly lacks the contour constructor used in this script. The interactive version runs in your browser.
