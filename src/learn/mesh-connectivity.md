<script setup>
import { withBase } from 'vitepress'
</script>

# Count disconnected pieces of a mesh

Three triangles can belong to one mesh while forming several separate pieces. Here the first two share an edge between points 1 and 2. The third uses its own three points. Count the triangles in each connected region, then join the pieces by editing a single point ID.

![The two teal triangles share the edge between point IDs 1 and 2. The orange triangle uses point IDs 4, 5 and 6.](/learn/figures/mesh-connectivity.webp)

## Run it

Both downloads use a VTK build that accepts rows of point IDs in `vtkPolyData(polys=...)`. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

The script generates the points and triangles with NumPy and prints the region sizes. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/mesh-connectivity-express.py')" download>Download mesh-connectivity-express.py</a> · <a :href="withBase('/learn/examples/mesh-connectivity.py')" download>Download mesh-connectivity.py</a>

::: code-group

```sh [VTK Express]
python mesh-connectivity-express.py
```

```sh [VTK pipeline]
python mesh-connectivity.py
```

:::

::: code-group

<<< @/public/learn/examples/express/mesh-connectivity-express.py{python} [VTK Express]

<<< @/public/learn/examples/mesh-connectivity.py{python} [VTK pipeline]

:::

## Read the result

Each row in `triangles` gives the three point IDs of a cell. Passing that table as `polys=triangles` lets VTK infer the offsets from the row width. For a mix of triangles and quads, pass a `vtkCellArray` with explicit offsets. `vtkConnectivityFilter` can walk from one cell to another through any shared point.

With `color_regions=True`, the filter writes a `RegionId` for each cell. Counting how often each ID appears gives **two pieces with 2 and 1 triangles**. Sorting the counts makes the answer independent of which region the filter visits first.

**Try joining the pieces at one vertex.** Change the last triangle from `[4, 5, 6]` to `[3, 5, 6]`. All three triangles now belong to one region. The coordinates stayed fixed throughout the exercise. The cell connectivity determined the result. [Connectivity analysis in the User’s Guide](/guide/visualization#connectivity-analysis)

The VTK Examples catalog demonstrates the same filter on two tetrahedralized spheres. [ConnectivityFilter](https://examples.vtk.org/site/PythonicAPI/Filtering/ConnectivityFilter/)
