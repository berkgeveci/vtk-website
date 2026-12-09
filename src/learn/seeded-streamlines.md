<script setup>
import { withBase } from 'vitepress'
</script>

# Trace streamlines from seed points

In a steadily rotating field, the velocity at `(x, y, 0)` is `(-y, x, 0)`. The vector is tangent to a circle about the origin. This gives you a check on a streamline calculation: a line traced from a seed should stay at that seed’s radius.

![Three turquoise arcs start at orange seeds on the positive x axis. The innermost arc nearly completes a circle.](/learn/figures/seeded-streamlines.webp)

## Run it

The script builds the field with NumPy. It requires a VTK build that accepts `input_arrays` on `vtkStreamTracer`. <a :href="withBase('/learn/examples/seeded-streamlines.py')" download>Download seeded-streamlines.py</a>

```sh
python seeded-streamlines.py
```

<<< @/public/learn/examples/seeded-streamlines.py{python}

## Read the result

`vtkImageData` supplies the grid positions. The NumPy array has one row per point and three columns for the velocity components. The tracer’s `vectors` role selects that named point field. Its other input, `source_connection`, supplies the three seed positions along the positive *x* axis.

Each streamline runs forward for three units of arc length. The inner seed lies at radius 0.5, where a full circle is about 3.14 units long. The outer seed lies at radius 1.5 and travels through a smaller angle over the same distance. The tube filter gives the output lines thickness for display.

**Try tracing backward.** Change `integration_direction` to `"backward"`. The paths should leave the same seeds in the opposite direction. To apply this technique to a measured velocity field, try the [Gulf of Aden surface currents](/showcases/aden).
