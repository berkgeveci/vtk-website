<script setup>
import { withBase } from 'vitepress'
</script>

# Slice a surface and save the curves

A plane passing through a ring can intersect both its inner and outer walls. This example generates a torus, cuts its triangulated surface with a horizontal plane, and writes the intersection as lines. The view keeps the original surface visible so you can locate the cut.

![Two orange rings mark the inner and outer intersections with a translucent blue torus.](/learn/figures/torus-section.webp)

## Run it

Both scripts generate their own geometry. Run either one from a directory where you can write `torus-section.vtp`. The Express version requires a VTK build that includes `vtkmodules.express`.

<a :href="withBase('/learn/examples/express/torus-section-express.py')" download>Download torus-section-express.py</a> · <a :href="withBase('/learn/examples/torus-section.py')" download>Download torus-section.py</a>

::: code-group

<<< @/public/learn/examples/express/torus-section-express.py{python} [VTK Express]

<<< @/public/learn/examples/torus-section.py{python} [VTK pipeline]

:::

Run `python torus-section-express.py` or `python torus-section.py`. Both show the translucent surface and write the same intersection curves.

## Read the result

`vtkPlane` describes the cutting surface by its origin and normal. `vtkCutter` intersects it with each triangle. At `z = 0.15` the two visible rings consist of 384 line segments, all lying in that plane.

In Express, `vx.parametric()` samples the torus, `cut()` computes the intersection immediately, and `section.write()` chooses the XML PolyData writer from the `.vtp` extension. In the pipeline version the writer and the orange representation share the cutter’s output. Changing the plane and rendering or writing again requests the new intersection. Open the saved file in ParaView to inspect the lines on their own.

`vx.view()` creates the scene. Each `view.show()` call adds a representation, so you can lower the torus opacity while keeping the cut lines bright and opaque.

**Try a vertical cut.** Change `normal` to `(1, 0, 0)` and rerun. The plane now passes through the hole along the ring’s axis. Look for one small loop on each side of the hole. [More cutting examples in the User’s Guide](/guide/visualization#cutting)
