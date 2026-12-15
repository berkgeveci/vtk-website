<script setup>
import { withBase } from 'vitepress'
</script>

# Sample elevation along a transect

A digital elevation model gives you heights on a regular grid. To measure a profile across Mount St. Helens, choose a line through the crater and ask for the elevation at evenly spaced positions along it. The line supplies the **sample locations**. The terrain supplies the **field to interpolate**.

![An oblique transect from A to B across the elevation grid, alongside the sampled elevation plotted against distance.](/learn/figures/terrain-transect.png)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

Download the script and crater grid to the same directory. Run with VTK and NumPy to write `terrain-transect.csv`. <a :href="withBase('/learn/examples/express/terrain-transect-express.py')" download>Download terrain-transect-express.py</a> · <a :href="withBase('/learn/examples/terrain-transect.py')" download>Download terrain-transect.py</a> · <a :href="withBase('/examples/st-helens-crater.vti')" download>Download st-helens-crater.vti</a>

::: code-group

```sh [VTK Express]
python terrain-transect-express.py
```

```sh [VTK pipeline]
python terrain-transect.py
```

:::

::: code-group

<<< @/public/learn/examples/express/terrain-transect-express.py{python} [VTK Express]

<<< @/public/learn/examples/terrain-transect.py{python} [VTK pipeline]

:::

## Read the result

The 120 line intervals produce 121 sample points. The line connects to the probe’s input with `>>`. The `source_data` argument supplies the image that VTK searches for each point. Elevation is a point-data array on that image. The grid’s *z* coordinate stays at zero.

All 121 positions fall inside the supplied grid. The CSV starts at an elevation of **1,401 m** and ends at **1,529 m**, about **6.46 km** from the start. The profile’s highest sampled elevation is **2,456 m**.

**Try extending the line.** Set the first coordinate of `end` to `east + 1000`. Now only 103 of the 121 points lie inside the grid. The probe’s `vtkValidPointMask` identifies the other 18. The CSV preserves their distances and records their elevations as `nan`, so a plot leaves a gap there. [Explore the crater in 3D](/showcases/st-helens)
