<script setup>
import { withBase } from 'vitepress'
import LearnWasmExample from '../.vitepress/theme/LearnWasmExample.vue'
</script>

# Turn a spring’s centerline into a tube

A polyline tells you where a wire runs. To give the wire thickness, pass the line through `vtkTubeFilter`. The filter places a ring of vertices around each point and connects neighboring rings. You choose the radius and how many sides each ring has.

<LearnWasmExample kind="spring" image="/learn/figures/spring-tube.webp" alt="The same coil made with a triangular cross-section on the left and a nearly circular 24-sided cross-section on the right." />

**Try it in the browser.** Rotate the spring until you can see an end face. Start with three sides, then slide up to 24. The flat faces become narrower, while the centerline and radius stay fixed. Watch how many triangles it takes to make the change.

## Run it in Python

Both downloads use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

The script generates the spring from 121 points. With VTK and NumPy installed, download the script and run it from a terminal. Close the first view before running the second command. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/spring-tube-express.py')" download>Download spring-tube-express.py</a> · <a :href="withBase('/learn/examples/spring-tube.py')" download>Download spring-tube.py</a>

::: code-group

```sh [VTK Express]
python spring-tube-express.py
python spring-tube-express.py --sides 24
```

```sh [VTK pipeline]
python spring-tube.py
python spring-tube.py --sides 24
```

:::

::: code-group

<<< @/public/learn/examples/express/spring-tube-express.py{python} [VTK Express]

<<< @/public/learn/examples/spring-tube.py{python} [VTK pipeline]

:::

## Check the triangle count

The Express script opens the view with one `vx.show()` call. Its `color` sets the tube’s appearance. The `camera` and `orientation_axes_visibility` keywords configure the view. Both scripts keep the same camera pose as you change the tube sides. The eye (`position`) looks toward the middle of the coil (`focal_point`), with *z* up (`view_up`).

There are 120 segments between the 121 centerline points. With three sides, each segment has three quadrilateral faces. Splitting each face into two triangles gives 720 triangles along the wire. Its two triangular end caps bring the total to **722**. With 24 sides, the walls need 5,760 triangles and each cap needs 22, for **5,804** in all.

The same filter makes thin paths easier to follow on a surface or through a flow field. [Measure along a horse mesh](./horse-surface-path) · [Trace streamlines from seed points](./seeded-streamlines) · [VTK Examples tube filter](https://examples.vtk.org/site/Python/PolyData/TubeFilter/)
