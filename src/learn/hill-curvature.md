<script setup>
import { withBase } from 'vitepress'
</script>

# Find a summit and a saddle with Gaussian curvature

Two points at the same elevation can have very different surroundings. Water runs away from a summit in every direction. At a mountain pass the ground rises toward the neighboring peaks and falls toward the valleys. Color a single terrain by elevation, then by Gaussian curvature to reveal the difference.

![Two views of the same hills, colored by elevation and Gaussian curvature, with a summit and saddle marked in both.](/learn/figures/hill-curvature.webp)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

The script generates the hills from a fixed random seed. Run each command and close the view before continuing. The script uses NumPy and a VTK build with named color arrays on surface representations and a lookup-table manager. It passes the selected field’s color stops to `vtkColorTransferFunction(node_values=stops)`. The December 6, 2026 wheel rejects this constructor keyword. [Tested VTK build](./#pythonic-examples) · [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/hill-curvature-express.py')" download>Download hill-curvature-express.py</a> · <a :href="withBase('/learn/examples/hill-curvature.py')" download>Download hill-curvature.py</a>

::: code-group

```sh [VTK Express]
python hill-curvature-express.py --elevation
python hill-curvature-express.py
```

```sh [VTK pipeline]
python hill-curvature.py --elevation
python hill-curvature.py
```

:::

::: code-group

<<< @/public/learn/examples/express/hill-curvature-express.py{python} [VTK Express]

<<< @/public/learn/examples/hill-curvature.py{python} [VTK pipeline]

:::

## Read the two fields

Elevation comes directly from each point’s *z* coordinate. Gaussian curvature is the product of the two principal curvatures. On a triangle mesh, VTK estimates it from the angles of the triangles meeting at each vertex. The perimeter has an incomplete ring of triangles, so the example masks that row of estimates and colors it gray.

| Marker | Elevation | Gaussian curvature | Local shape |
| --- | ---: | ---: | --- |
| Black, summit | 3.91 | +0.270 | The surface bends the same way in both principal directions. |
| Magenta, saddle | 2.01 | −0.062 | One direction bends up and the other bends down. |

The curvature map puts zero at cream, negative values in blue, and positive values in orange. Magnitudes above 0.2 share the end colors so you can see gentler changes across the hills. The printed measurements use the original interior values.

**Try finding a bowl.** Rotate the terrain to locate a depression framed by hills. Its bottom can have positive Gaussian curvature just like a summit. Use the elevation view to tell them apart. [VTK Examples curvature bands and glyphs](https://examples.vtk.org/site/PythonicAPI/Visualization/CurvatureBandsWithGlyphs/)
