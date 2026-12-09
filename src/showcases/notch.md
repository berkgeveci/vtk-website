---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Stress around a notch

Where does a loaded plate carry the most stress? Two opposing notches narrow the plate in the middle. The simulation shows how strongly that change in shape concentrates stress.

![A finite-element plate with a band of warmer colors between its two notches.](/showcase/notch.webp)

Color shows the first normal-stress component from the finite-element solution, with warm colors marking higher values. VTK extracts the surface of the volume mesh and interpolates the nodal values across its faces. A faint mesh overlay shows where the solution was sampled.

[View the source dataset](https://github.com/pyvista/data/blob/master/Data/notch_stress_fixed.vtk) · [Explore surface extraction in VTK](https://vtk.org/doc/nightly/html/classvtkDataSetSurfaceFilter.html)

## Reproduce the analysis in Python

The script normalizes the stress by the median at the ends of the plate and extracts the contour at twice that reference value. It writes the surface and contour as VTK files and can render them to a PNG.

<a :href="withBase('/examples/notch-stress.py')" download>Download the Python script</a> · [Download the source mesh](https://raw.githubusercontent.com/pyvista/data/master/Data/notch_stress_fixed.vtk)

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python notch-stress.py notch_stress_fixed.vtk --image notch-stress.png
```

<<< @/public/examples/notch-stress.py{python}
