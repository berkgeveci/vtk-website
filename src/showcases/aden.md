---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Currents in the Gulf of Aden

How do currents curve as they cross the Gulf of Aden? The speed field shows where water is moving quickly. Tracing lines through the velocity field reveals the shape of that movement, including loops and turns.

![Near-surface streamlines in the Gulf of Aden, colored by current speed.](/showcase/aden.webp)

VTK reads the structured ocean grid, selects the uppermost model layer, and traces streamlines through its horizontal velocity field. The warmer lines mark faster currents. Each line follows the velocity field at one model instant.

[Explore the 2020 IEEE SciVis Contest data](https://kaust-vislab.github.io/SciVis2020/data.html) · [See how VTK traces streamlines](https://vtk.org/doc/nightly/html/classvtkStreamTracer.html)

## Trace the currents in Python

The download contains the uppermost grid layer. The script flattens it to a local map, removes land cells using the dataset’s temperature mask, and traces lines forward and backward from seed points in the water. Add `--view` to see lines colored by **Speed** over the water surface. The command also writes `aden-water.vtp` and `aden-streamlines.vtp`.

<a :href="withBase('/examples/aden-streamlines.py')" download>Download the Python script</a> · <a :href="withBase('/examples/aden-surface.vts')" download>Download the surface layer (.vts)</a>

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python aden-streamlines.py aden-surface.vts
```

<<< @/public/examples/aden-streamlines.py{python}
