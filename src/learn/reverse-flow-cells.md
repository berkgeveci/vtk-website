<script setup>
import { withBase } from 'vitepress'
</script>

# Measure the area of reversed flow

In a flow simulation past a blunt fin, some fluid near the wall moves upstream. How much of a two-dimensional mesh section has a mean streamwise velocity of −0.01 m/s or less? The simulation stores velocity at **points**, while the region to measure consists of **cells**.

![A mesh section with the cells selected near the wall shaded in rust. Axes show streamwise position and height in millimeters.](/learn/figures/reverse-flow-cells.png)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

Use a VTK build that accepts the `input_arrays` keyword on `vtkThreshold`. Put the two downloads in the same working directory. The script prints the result and runs without a display. <a :href="withBase('/learn/examples/express/reverse-flow-cells-express.py')" download>Download reverse-flow-cells-express.py</a> · <a :href="withBase('/learn/examples/reverse-flow-cells.py')" download>Download reverse-flow-cells.py</a> · <a :href="withBase('/ecosystem/blunt-fin-section.vtu')" download>Download blunt-fin-section.vtu</a>

::: code-group

```sh [VTK Express]
python reverse-flow-cells-express.py
```

```sh [VTK pipeline]
python reverse-flow-cells.py
```

:::

::: code-group

<<< @/public/learn/examples/express/reverse-flow-cells-express.py{python} [VTK Express]

<<< @/public/learn/examples/reverse-flow-cells.py{python} [VTK pipeline]

:::

## Read the result

`vtkPointDataToCellData` averages the values at each cell’s vertices. The threshold’s `scalars` role explicitly selects the resulting cell array named `Streamwise velocity`. `THRESHOLD_LOWER` keeps the whole cell when its mean is at or below the specified bound. [Work with named arrays and filter roles](/guide/pythonic-vtk#work-with-named-arrays-and-filter-roles)

With the supplied section, **308 cells cover 11.97 mm²**. `vtkIntegrateAttributes` computes the area of the selected two-dimensional cells. Coordinates are in meters, so the script multiplies square meters by one million.

**Try a stricter cutoff.** Change `lower_threshold` to `-0.015`. At 15 mm/s upstream, the region shrinks to 128 cells covering 5.63 mm². If you want the boundary to pass *through* a cell wherever the point field crosses the cutoff, use a clip filter. [Compare with the clipped-area example](/features/filters#measure-reverse-flow-ahead-of-a-fin)
