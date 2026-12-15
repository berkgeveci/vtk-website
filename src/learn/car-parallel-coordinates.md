<script setup>
import { withBase } from 'vitepress'
import LearnChartExample from '../.vitepress/theme/LearnChartExample.vue'
</script>

# Brush car records in parallel coordinates

Each line connects four measurements for one car. The orange lines meet both the fuel-economy and weight limits. Each axis keeps its own units and range as the selection changes.

<LearnChartExample kind="cars" image="/learn/figures/car-parallel-coordinates.webp" alt="Orange lines highlight the cars that meet both limits on four parallel axes." />

**Try it in the browser.** Start with at least 30 mpg and at most 2,500 lb. **80 of 398 cars** qualify. Follow their lines to the cylinder axis and they all end at four. Lower the weight limit to 2,200 lb to keep **64 cars**. Expand the list to inspect their names. At 1,500 lb the selection is empty.

## Run it in Python

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and data in the same directory. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/car-parallel-coordinates-express.py')" download>Download car-parallel-coordinates-express.py</a> · <a :href="withBase('/learn/examples/car-parallel-coordinates.py')" download>Download car-parallel-coordinates.py</a> · <a :href="withBase('/learn/data/cars.json')" download>Download cars.json (17 KiB)</a>

::: code-group

```sh [VTK Express]
python car-parallel-coordinates-express.py
python car-parallel-coordinates-express.py --mpg 30 --weight 2200
```

```sh [VTK pipeline]
python car-parallel-coordinates.py
python car-parallel-coordinates.py --mpg 30 --weight 2200
```

:::

::: code-group

<<< @/public/learn/examples/express/car-parallel-coordinates-express.py{python} [VTK Express]

<<< @/public/learn/examples/car-parallel-coordinates.py{python} [VTK pipeline]

:::

## Keep the link to the table

In the Express script, `vx.extract_selection(table, selection)` passes the full table and the matching row IDs to the two inputs of `vtkExtractSelection`. The result carries `vtkOriginalRowIds`, which lets you look up names in the full table even after extraction. A `vtkChartParallelCoordinates` in a context view uses the same row IDs to highlight the matching lines. The browser sends the numeric limits to the VTK array calculator and thresholds the result. Each selected point carries its source row ID.

The JSON contains names and four numeric columns from the VTK Examples car table, in the original row order. [Source table](https://gitlab.kitware.com/vtk/vtk-examples/-/blob/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/cars.csv) · [VTK Examples parallel-coordinates extraction](https://examples.vtk.org/site/Python/InfoVis/ParallelCoordinatesExtraction/)
