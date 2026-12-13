<script setup>
import { withBase } from 'vitepress'
</script>

# Find a distorted mesh element

A simulation reports results by element ID. If you extract a bad element into a new mesh, VTK numbers the output cells from zero. How do you tell the simulation team which element to fix? Start with two triangles of equal base length. One is equilateral and the other is only 0.01 units high.

![Two triangles drawn at the same scale. Element 101 is equilateral with aspect ratio 1.00. Element 108 is nearly flat with aspect ratio 57.74.](/learn/figures/mesh-quality.webp)

## Run it

Both downloads use a VTK build that accepts rows of point IDs in `vtkPolyData(polys=...)`. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

With VTK and NumPy installed, download the script and run it in a terminal. It creates the mesh and prints the selection. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/mesh-quality-express.py')" download>Download mesh-quality-express.py</a> · <a :href="withBase('/learn/examples/mesh-quality.py')" download>Download mesh-quality.py</a>

::: code-group

```sh [VTK Express]
python mesh-quality-express.py
```

```sh [VTK pipeline]
python mesh-quality.py
```

:::

::: code-group

<<< @/public/learn/examples/express/mesh-quality-express.py{python} [VTK Express]

<<< @/public/learn/examples/mesh-quality.py{python} [VTK pipeline]

:::

## Read the result

`vtkMeshQuality` writes one aspect ratio per triangle to the cell array `Quality`. An equilateral triangle scores 1. As the third vertex approaches the base, the ratio grows. The thin triangle scores **57.74** and is the only one above the chosen limit of 10.

`np.flatnonzero` returns the cell indices that satisfy the test. The mesh goes to port 0 of `vtkExtractSelection` and the selection goes to port 1. Express connects those same inputs with `rated.extract_selection(selection)`. The output identifies the same triangle three ways. [Pythonic VTK and multiple input ports](/guide/pythonic-vtk#connect-algorithms-or-pass-data)

| Output cell index | Input cell index (`vtkOriginalCellIds`) | Simulation ID (`ElementId`) |
| ---: | ---: | ---: |
| 0 | 1 | 108 |

**Try repairing element 108.** Change its third vertex from `[2.5, 0.01, 0]` to `[2.5, np.sqrt(3) / 2, 0]`. Both triangles now score 1 and the selection is empty.

This lesson combines two VTK Examples that measure mesh quality and recover original IDs after extraction. [MeshQuality](https://examples.vtk.org/site/PythonicAPI/PolyData/MeshQuality/) · [ExtractSelectionOriginalId](https://examples.vtk.org/site/PythonicAPI/PolyData/ExtractSelectionOriginalId/)
