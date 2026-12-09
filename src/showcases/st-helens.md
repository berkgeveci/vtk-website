---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# The breached crater of Mount St. Helens

Where does the summit crater open into the surrounding terrain? An oblique view shows the break in the rim and the valleys leading down the volcano’s flanks.

![An oblique view of Mount St. Helens rendered from a digital elevation model.](/showcase/st-helens.webp)

VTK turns a regular grid of elevation measurements into a 3D surface. Color follows elevation, and lighting reveals the ridges and gullies. The vertical scale is exaggerated by a factor of 1.6.

[View the source elevation model](https://github.com/pyvista/data/blob/master/Data/SainteHelens.dem) · [Explore the VTK elevation warp](https://vtk.org/doc/nightly/html/classvtkWarpScalar.html)

## Build the terrain in Python

The script warps the elevation grid vertically and computes surface normals for lighting. Add `--view` to explore the crater in 3D with the surface colored by elevation. The script also writes the shaded terrain geometry to `mount-st-helens.vtp`.

<a :href="withBase('/examples/mount-st-helens.py')" download>Download the Python script</a> · [Download the elevation grid (.dem)](https://raw.githubusercontent.com/pyvista/data/master/Data/SainteHelens.dem)

Run in a [VTK 10 Python environment](/getting-started/python#installation).

```bash
python mount-st-helens.py SainteHelens.dem
```

<<< @/public/examples/mount-st-helens.py{python}
