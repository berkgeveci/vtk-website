---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Around the blunt fin

Water flowing over a plate begins to separate before it reaches the fin. As the water rolls up near the plate and sweeps around the nose, it forms a horseshoe vortex.

![Streamlines and a vortex surface around the curved leading edge of the fin.](/showcase/fin.webp)

This is Berk Geveci’s steady OpenFOAM simulation in water at a Reynolds number of 1,000. Turquoise streamlines show the direction of the flow. The orange surface follows a vortex criterion near the base of the fin. On the centerline, flow separates about 1.78 fin thicknesses upstream. The primary vortex is closer to the nose, about 0.60 thicknesses upstream.

The fin geometry comes from Hung and Buning’s NASA study of supersonic junction flow. Here the same shape lets us look closely at laminar separation in water.

[Trace the reverse flow in Python](/whats-new/#blunt-fin-python) · [Read the original NASA study](https://ntrs.nasa.gov/citations/19840038514) · [See the VTK OpenFOAM reader](https://vtk.org/doc/nightly/html/classvtkOpenFOAMReader.html)

## Explore the vortex in Python

The script uses a crop of the unstructured simulation mesh near the plate. It contours the precomputed λ₂ field and traces streamlines from four heights in the upstream boundary layer. The crop limits how far the traces can extend. Add `--view` to rotate the translucent vortex surface and the stream tubes together. The command also writes `fin-vortex.vtp` and `fin-streamlines.vtp`.

<a :href="withBase('/examples/blunt-fin-vortex.py')" download>Download the Python script</a> · <a :href="withBase('/examples/blunt-fin-near-wall.vtu')" download>Download the near-wall mesh (.vtu)</a>

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python blunt-fin-vortex.py blunt-fin-near-wall.vtu
```

<<< @/public/examples/blunt-fin-vortex.py{python}
