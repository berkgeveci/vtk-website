<script setup>
import { withBase } from 'vitepress'
</script>

# Reconstruct a surface from the Armadillo’s points

A scanner can measure positions on a figurine without telling you how to connect them. Start with the vertices of the Stanford Armadillo, discard its faces, and reconstruct a surface. The fingers and ears make it easy to see what changes when you double the sampling resolution.

![The Armadillo as separate points, a coarse surface, and a finer surface with more clearly separated fingers.](/learn/figures/armadillo-surface.webp)

## Run it

Both downloads use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

Save the script and the PLY file in the same directory. Each command opens its own view. Close the window to continue. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/armadillo-surface-express.py')" download>Download armadillo-surface-express.py</a> · <a :href="withBase('/learn/examples/armadillo-surface.py')" download>Download armadillo-surface.py</a> · [Download Armadillo.ply (6.3 MiB)](https://gitlab.kitware.com/vtk/vtk-examples/-/raw/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/Armadillo.ply?inline=false)

::: code-group

```sh [VTK Express]
python armadillo-surface-express.py --points
python armadillo-surface-express.py --resolution 64
python armadillo-surface-express.py --resolution 128
```

```sh [VTK pipeline]
python armadillo-surface.py --points
python armadillo-surface.py --resolution 64
python armadillo-surface.py --resolution 128
```

:::

::: code-group

<<< @/public/learn/examples/express/armadillo-surface-express.py{python} [VTK Express]

<<< @/public/learn/examples/armadillo-surface.py{python} [VTK pipeline]

:::

## Read the reconstruction

`vtkPolyData(points=mesh.points)` gives the reconstruction **172,974 points and zero cells**. The point preview draws every tenth point so you can see the gaps. Both surface reconstructions use every point.

1. Estimate a normal at each point from ten neighbors. The graph traversal gives neighboring normals consistent directions.
2. Sample signed distances on a regular grid around the figure. The padded bounds leave room outside the scan. Increasing the resolution also shrinks the neighborhood radius used to compute each distance.
3. Extract the zero-distance surface. The resulting polygons connect samples from the distance grid.

On the tested build the 64³ grid produced **21,783 polygons**, and 128³ produced **79,476**. Look at the fingers on the outstretched hand. Some blend together in the coarser reconstruction. Try `--resolution 192` to see what a finer grid can recover. Doubling the resolution along all three axes requires eight times as many grid samples.

Model courtesy of the Stanford University Computer Graphics Laboratory. [Stanford 3D Scanning Repository and terms of use](https://graphics.stanford.edu/data/3Dscanrep/) · [VTK Examples surface reconstruction](https://examples.vtk.org/site/PythonicAPI/Points/ExtractSurface/)
