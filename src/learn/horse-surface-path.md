<script setup>
import { withBase } from 'vitepress'
</script>

# Measure a path along a horse mesh

How far apart are a horse’s front and rear hooves? A straight line measures the gap through space. A route constrained to the surface must travel up one leg, across the belly and down the other. Draw both paths between the same two vertices.

![A red path follows the horse’s legs and belly while a turquoise line spans the gap between the marked hooves.](/learn/figures/horse-surface-path.webp)

## Run it

Both downloads use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

Save the script beside the original triangulated mesh. The default vertex IDs select the two marked hooves in this file. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/horse-surface-path-express.py')" download>Download horse-surface-path-express.py</a> · <a :href="withBase('/learn/examples/horse-surface-path.py')" download>Download horse-surface-path.py</a> · [Download horse.vtp (719 KiB)](https://gitlab.kitware.com/vtk/vtk-examples/-/raw/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/horse.vtp?inline=false)

::: code-group

```sh [VTK Express]
python horse-surface-path-express.py --vertices 347 604
```

```sh [VTK pipeline]
python horse-surface-path.py --vertices 347 604
```

:::

::: code-group

<<< @/public/learn/examples/express/horse-surface-path-express.py{python} [VTK Express]

<<< @/public/learn/examples/horse-surface-path.py{python} [VTK pipeline]

:::

## Compare the distances

Dijkstra’s algorithm treats each triangle edge as a connection weighted by its length. Summing the **227 edge lengths** along the chosen route gives **0.22631** in mesh coordinates. The turquoise line measures **0.12207**. The shortest edge route is **1.85 times** as long.

The continuous surface also admits paths across triangle interiors. This particular filter searches the edge graph, so mesh resolution and triangulation can affect the answer. The tube radius and marker size affect only the drawing.

**Try reversing the endpoints.** Run with `--vertices 604 347`. The distance should stay the same. You can also select any other pair of distinct vertex IDs in the file. [VTK Examples Dijkstra surface path](https://examples.vtk.org/site/PythonicAPI/PolyData/DijkstraGraphGeodesicPath/)
