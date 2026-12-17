---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Inside the knee

A single slice shows one cross-section of the joint. Volume rendering combines the slices into a view of how the bones fit together.

![A VTK volume rendering of the knee with dense structures highlighted in warm ivory.](/showcase/knee.webp)

This rendering uses the Visible Woman knee volume. A transfer function assigns color and opacity to scan intensities. Lower intensities contribute little to the image, while higher intensities bring the bone into view.

[Explore the scan in your browser](/whats-new/#knee-scan) · [View the source dataset](https://github.com/pyvista/data/blob/master/Data/vw_knee.slc) · [Explore a Python volume-rendering example](https://examples.vtk.org/site/Python/VolumeRendering/SimpleRayCast/)

## Render the scan in Python

The script shows the original scan as a volume representation. Its transfer functions set the color and opacity at each intensity. The view positions the camera and saves the GPU ray-cast image to `knee-volume.png`. Run it on a machine that can render with OpenGL or WebGPU.

<a :href="withBase('/examples/knee-volume.py')" download>Download the Python script</a> · [Download the knee volume (.slc)](https://raw.githubusercontent.com/pyvista/data/master/Data/vw_knee.slc)

Run in a [VTK 10 Python environment](/getting-started/python#installation).

```bash
python knee-volume.py vw_knee.slc
```

<<< @/public/examples/knee-volume.py{python}
