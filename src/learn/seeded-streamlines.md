<script setup>
import { withBase } from 'vitepress'
</script>

# Trace streamlines from seed points

In a steadily rotating field, the velocity at `(x, y, 0)` is `(-y, x, 0)`. The vector is tangent to a circle about the origin. This gives you a check on a streamline calculation: a line traced from a seed should stay at that seed’s radius.

![Three turquoise arcs start at orange seeds on the positive x axis. The innermost arc nearly completes a circle.](/learn/figures/seeded-streamlines.webp)

## Run it

Both scripts build the field with NumPy and require a VTK build that accepts `input_arrays` on `vtkStreamTracer`. The Express version also requires `vtkmodules.express`.

<a :href="withBase('/learn/examples/express/seeded-streamlines-express.py')" download>Download seeded-streamlines-express.py</a> · <a :href="withBase('/learn/examples/seeded-streamlines.py')" download>Download seeded-streamlines.py</a>

::: code-group

<<< @/public/learn/examples/express/seeded-streamlines-express.py{python} [VTK Express]

<<< @/public/learn/examples/seeded-streamlines.py{python} [VTK pipeline]

:::

Run `python seeded-streamlines-express.py` or `python seeded-streamlines.py`. Each prints `3 streamlines` and opens the view.

## Read the result

`vtkImageData` supplies the grid positions. The NumPy array has one row per point and three columns for the velocity components. The tracer’s `vectors` role selects that named point field. In Express, `vx.line()` produces the seed points and `field.streamlines(source_data=seeds, ...)` traces the paths immediately. The pipeline version connects the line source to the tracer using `source_connection`. Moving the line’s endpoints makes the next render recalculate the paths and their tubes.

Each streamline runs forward for three units of arc length. The inner seed lies at radius 0.5, where a full circle is about 3.14 units long. The outer seed lies at radius 1.5 and travels through a smaller angle over the same distance. In the Express scene, `vx.view()` creates the view. One `view.show()` call draws the paths as turquoise tubes and the other marks the original seed points in orange.

**Try tracing backward.** Change `integration_direction` to `"backward"`. The paths should leave the same seeds in the opposite direction. To apply this technique to a measured velocity field, try the [Gulf of Aden surface currents](/showcases/aden).

## Move the seeds through a kitchen {#kitchen-airflow}

What part of a room does air from a window reach? The kitchen simulation has a door, two windows, a cooktop and a hood. Its structured grid stores velocity at 11,424 points. Release a line of seeds near one window, then raise the line while keeping the velocity field fixed.

![Streamlines from a low seed line stay in the lower half of the kitchen. Some paths from the raised line curve toward the ceiling.](/learn/figures/kitchen-airflow.webp)

Save the script and extract the grid beside it. Use a VTK build with the stream tracer’s named `vectors` role. The December 6, 2026 nightly wheel lacks that constructor property. <a :href="withBase('/learn/examples/express/kitchen-airflow-express.py')" download>Download kitchen-airflow-express.py</a> · <a :href="withBase('/learn/examples/kitchen-airflow.py')" download>Download kitchen-airflow.py</a> · <a :href="withBase('/learn/data/kitchen.zip')" download>Download kitchen.zip (763 KiB)</a>

::: code-group

```sh [VTK Express]
python -m zipfile -e kitchen.zip .
python kitchen-airflow-express.py
python kitchen-airflow-express.py --height 1.6
```

```sh [VTK pipeline]
python -m zipfile -e kitchen.zip .
python kitchen-airflow.py
python kitchen-airflow.py --height 1.6
```

:::

Close the first window before opening the second. The red line places 20 seeds. With the line at *z* = 0.71, the highest point on any of the 20 streamlines is **1.21**. Raising the seeds to *z* = 1.60 still produces 20 lines, but now some reach **2.49**, near the ceiling. The highest point tells you something the line count alone misses.

<details>
<summary>Read the kitchen example</summary>

::: code-group

<<< @/public/learn/examples/express/kitchen-airflow-express.py{python} [VTK Express]

<<< @/public/learn/examples/kitchen-airflow.py{python} [VTK pipeline]

:::

</details>

The tracer follows the point array named `velocity`. A second branch of the pipeline takes index extents from the same grid to draw the windows, door, cooktop and hood at their simulated locations. Rotate the room to see which paths pass above the cooktop. [VTK Examples kitchen airflow](https://examples.vtk.org/site/PythonicAPI/Visualization/Kitchen/)
