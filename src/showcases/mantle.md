---
aside: false
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Inside Earth’s mantle

Where are the hotter and colder structures beneath Earth’s surface? A simulation gives us a temperature at each location. Drawing surfaces at two temperatures relative to the surrounding mantle reveals structures that a surface map hides.

![Orange and cyan temperature anomaly surfaces inside a spherical coordinate grid.](/showcase/mantle.webp)

Orange marks a temperature anomaly of +300 K and cyan marks −300 K. The wire grid gives the surfaces a frame of reference. The rendering uses a spatially subsampled snapshot of the mantle convection model from the 2021 IEEE SciVis Contest.

[Explore the original data](https://scivis2021.netlify.app/data/) · [See the VTK contour filter](https://vtk.org/doc/nightly/html/classvtkContourFilter.html)

## Extract the anomaly surfaces in Python

The download contains coordinates and temperature anomalies from the subsampled contest snapshot used above. The script converts spherical coordinates to Cartesian points, builds a structured grid, and extracts the two surfaces. Add `--view` to color the two surfaces by **Temperature anomaly (K)**. The script also writes the field to `mantle-anomalies.vtp`.

<a :href="withBase('/examples/mantle-anomalies.py')" download>Download the Python script</a> · <a :href="withBase('/examples/mantle-010.npz')" download>Download the mantle snapshot (.npz)</a>

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python mantle-anomalies.py mantle-010.npz
```

<<< @/public/examples/mantle-anomalies.py{python}
