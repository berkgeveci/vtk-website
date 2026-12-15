<script setup>
import { withBase } from 'vitepress'
</script>

# Simplify a pine root without losing its fine branches

A pine root extracted from an MRI volume has a thick central stem and a tangle of fine branches. How many triangles can you remove while preserving their shape? Give the decimator a target reduction and an error limit, then measure how far it gets.

![A pine-root surface beside two close views of the same branches showing the triangle edges at different error limits.](/learn/figures/pine-root-decimation.webp)

## Run it

Both downloads use `camera.pose` to frame the scene. The Express version also uses `vtkmodules.express`. [Tested VTK build](./#pythonic-examples)

Download the script and mesh into one directory. Close each view before running the next command. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/pine-root-decimation-express.py')" download>Download pine-root-decimation-express.py</a> · <a :href="withBase('/learn/examples/pine-root-decimation.py')" download>Download pine-root-decimation.py</a> · [Download pine_root.tri (24 MiB)](https://gitlab.kitware.com/vtk/vtk-examples/-/raw/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/pine_root.tri?inline=false)

::: code-group

```sh [VTK Express]
python pine-root-decimation-express.py --original
python pine-root-decimation-express.py
python pine-root-decimation-express.py --error 0.5
```

```sh [VTK pipeline]
python pine-root-decimation.py --original
python pine-root-decimation.py
python pine-root-decimation.py --error 0.5
```

:::

::: code-group

<<< @/public/learn/examples/express/pine-root-decimation-express.py{python} [VTK Express]

<<< @/public/learn/examples/pine-root-decimation.py{python} [VTK pipeline]

:::

## Compare the error limits

The input has **351,536 triangles**. A `target_reduction` of 0.9 asks to remove 90% of them. With `error_is_absolute=True`, the filter interprets the error limit in the mesh’s coordinate system. With `accumulate_error=True`, it carries local errors forward as it removes vertices.

| Absolute error limit | Triangles remaining | Reduction achieved |
| ---: | ---: | ---: |
| 0.0005 | 227,750 | 35.2% |
| 0.5 | 42,834 | 87.8% |

At the stricter setting, the filter runs out of eligible vertices well before it reaches its target. The silhouettes look similar from across the room. Add `--detail` to either command to frame the same branch junction and draw the triangle edges, as in the figure. Look for the larger triangles and angular edges in the looser result.

**Try a tolerance between the two.** Run with `--error 0.05` and compare the printed reduction and the branch contours. The catalog example also shows how to remove disconnected fragments by selecting the largest connected region. [VTK Examples pine-root decimation](https://examples.vtk.org/site/PythonicAPI/VisualizationAlgorithms/PineRootDecimation/)
