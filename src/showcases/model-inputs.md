---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# From mesh to model input

A flow solver places cells where it needs accuracy. A learning algorithm may expect a rectangular array instead. We can query the original mesh at evenly spaced locations and keep track of which samples fall inside the fluid.

![A regular grid of flow-speed samples with the interior of the fin masked out.](/showcase/samples.webp)

This image comes from a 168 × 106 grid sampled just above the plate in the [blunt-fin simulation](/showcases/fin). Color shows speed, from slow blue to faster yellow and orange. The dark shape is the fin. A separate validity mask allows the model to distinguish a point outside the fluid from water moving at zero speed.

The same workflow can produce arrays of velocity components or pressure and export them for training. The sampling spacing determines how much of the original flow structure survives.

[Explore sampling in VTK](https://vtk.org/doc/nightly/html/classvtkProbeFilter.html) · [Work with VTK arrays in Python](https://www.kitware.com/datasets-are-python-objects/)

## Sample the mesh in Python

Probe the flow 2 mm above the plate. The script saves velocity, speed, the Boolean validity mask, and the grid origin and spacing in `fin-model-inputs.npz`. Load it with `numpy.load` and use `speed[valid]` to select samples inside the fluid. The two spatial array axes are ordered `(y, x)`.

Unlike the other showcases, this script also runs on the stable VTK 9.7 release.

<a :href="withBase('/examples/mesh-to-model.py')" download>Download the Python script</a> · <a :href="withBase('/examples/blunt-fin-near-wall.vtu')" download>Download the near-wall mesh (.vtu)</a>

```bash
python -m pip install "vtk>=9.7.1" numpy
python mesh-to-model.py blunt-fin-near-wall.vtu
```

<<< @/public/examples/mesh-to-model.py{python}
