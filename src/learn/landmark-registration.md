<script setup>
import { withBase } from 'vitepress'
</script>

# Align two coordinate systems from landmarks

A scanner and a tracking device measure the same four landmarks in different coordinate systems. Fit a rigid transform with those four pairs, then predict where a fifth point should appear. Keeping that checkpoint out of the fit gives you an independent test of the registration.

![Source and target coordinates projected onto the x–y plane. The landmark triangle turns a quarter turn, and the checkpoint moves from (1, 2) to (0, 4). A and D differ in height and overlap in this projection.](/learn/figures/landmark-registration.webp)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

The script contains both sets of coordinates and prints the predicted position and its distance from the measured checkpoint. It runs in a terminal with VTK and NumPy. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/landmark-registration-express.py')" download>Download landmark-registration-express.py</a> · <a :href="withBase('/learn/examples/landmark-registration.py')" download>Download landmark-registration.py</a>

::: code-group

```sh [VTK Express]
python landmark-registration-express.py
```

```sh [VTK pipeline]
python landmark-registration.py
```

:::

::: code-group

<<< @/public/learn/examples/express/landmark-registration-express.py{python} [VTK Express]

<<< @/public/learn/examples/landmark-registration.py{python} [VTK pipeline]

:::

## Read the result

The rows in `source` and `target` are paired in the same order. The first pair places the source origin at **(2, 3, 4)** in the target. The second pair points the source x axis along the target y axis. Together the four pairs describe a 90° rotation about z followed by a translation. Rigid-body mode preserves distances.

The pipeline script applies the fitted transform to a point with `TransformPoint()`. The Express script puts the checkpoint in a `vtkPolyData` and passes it to `vx.transform()`, which can apply the same registration to a whole set of points.

You can check the fifth point by hand. Rotating **(1, 2, 3)** gives **(−2, 1, 3)**. Adding **(2, 3, 4)** gives **(0, 4, 7)**. The script predicts that position and prints a distance of **0.000000** at six decimal places.

**Try a noisy checkpoint.** Change its measured target from `[0, 4, 7]` to `[0, 4, 7.25]`. The fitted transform gives the same prediction, and the measured distance increases to **0.25**.

The corresponding C++ example shows the landmark pairs and the transformed geometry in a scene. [LandmarkTransform](https://examples.vtk.org/site/Cxx/Filtering/LandmarkTransform/)
