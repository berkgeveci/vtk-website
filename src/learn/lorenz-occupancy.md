<script setup>
import { withBase } from 'vitepress'
import LearnWasmExample from '../.vitepress/theme/LearnWasmExample.vue'
</script>

# Where does the Lorenz trajectory spend its time?

A line through the Lorenz attractor shows the order in which a trajectory crosses its two lobes. To see where it spends time, divide space into bins and count samples taken at equal time intervals.

<LearnWasmExample kind="lorenz" image="/learn/figures/lorenz-occupancy.webp" alt="Two amber surfaces enclose regions of the Lorenz attractor visited with different frequencies." />

**Try it in the browser.** Raise the minimum visit count from 2 to 7. Both surfaces come from the same **47,200 samples** and **6,327 occupied bins**. The surface shrinks from **29,516 to 18,528 triangles**. Overlay the first 2,050 samples to see how a single path passes through the densely visited regions.

## Run it in Python

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and data in the same directory. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/lorenz-occupancy-express.py')" download>Download lorenz-occupancy-express.py</a> · <a :href="withBase('/learn/examples/lorenz-occupancy.py')" download>Download lorenz-occupancy.py</a> · <a :href="withBase('/learn/data/lorenz-samples.vtp')" download>Download lorenz-samples.vtp (1.0 MiB)</a>

::: code-group

```sh [VTK Express]
python lorenz-occupancy-express.py
python lorenz-occupancy-express.py --visits 7 --path
```

```sh [VTK pipeline]
python lorenz-occupancy.py
python lorenz-occupancy.py --visits 7 --path
```

:::

::: code-group

<<< @/public/learn/examples/express/lorenz-occupancy-express.py{python} [VTK Express]

<<< @/public/learn/examples/lorenz-occupancy.py{python} [VTK pipeline]

:::

## Turn counts into a surface

Each count belongs at the center of a bin. The image therefore starts half a bin inside the histogram bounds. VTK stores the *x* index fastest, so Python flattens the NumPy counts in Fortran order. For a minimum of seven visits, contour at 6.5 to separate neighboring samples with counts of six and seven.

The download fixes one numerical trajectory so you can compare desktop and browser results. It uses the Lorenz parameters σ = 10, ρ = 28 and β = 8/3, starts at (1, 1, 1), and samples every 0.0125 time units. The first 800 samples are discarded. [VTK Examples Lorenz flow](https://examples.vtk.org/site/PythonicAPI/Visualization/Lorenz/)

The December 6, 2026 public nightly lacks the contour constructor used in this script. The interactive version runs in your browser.
