<script setup>
import { withBase } from 'vitepress'
</script>

# Find the open boundary of a surface

Removing one face from a closed triangular shell leaves a hole. You can find its rim by counting how many polygons use each edge. On this tetrahedron, every edge starts with two incident triangles. Removing the sloping face exposes three edges that each belong to just one triangle.

![Three orange line segments trace the rim of the missing face. The three blue faces meet inside the rim.](/learn/figures/boundary-edges.webp)

## Run it

Both downloads pass triangle rows to `vtkPolyData(polys=...)` and use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

Run the script in a VTK Python environment with NumPy and scientific views. It prints the two counts and opens a window where you can rotate the shell. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/boundary-edges-express.py')" download>Download boundary-edges-express.py</a> · <a :href="withBase('/learn/examples/boundary-edges.py')" download>Download boundary-edges.py</a>

::: code-group

```sh [VTK Express]
python boundary-edges-express.py
```

```sh [VTK pipeline]
python boundary-edges.py
```

:::

::: code-group

<<< @/public/learn/examples/express/boundary-edges-express.py{python} [VTK Express]

<<< @/public/learn/examples/boundary-edges.py{python} [VTK pipeline]

:::

## Read the result

`vtkFeatureEdges` can also return sharp creases, edges shared by two faces, and edges shared by three or more faces. The constructor enables only boundary edges. This gives **0 lines for the closed shell** and **3 lines for the open shell**.

The view contains two representations. The blue one draws the remaining polygons. The orange one draws the lines extracted by the filter. Rotating the scene keeps the lines attached to the rim. [Views and representations in the User’s Guide](/guide/system-overview#views-and-representations)

**Try removing a second face.** Change `polys=faces[:-1]` to `polys=faces[:-2]`. The two remaining triangles share one edge. The other **four edges** form the new boundary.

The classic Python example applies the same test to the inner and outer rims of a disk. [BoundaryEdges](https://examples.vtk.org/site/Python/Meshes/BoundaryEdges/)
