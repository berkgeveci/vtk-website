<script setup>
import { withBase } from 'vitepress'
</script>

# Extract surfaces from a labeled image

In the knee pipeline, intensity changes continuously through a scan. In a segmentation, an integer identifies the material at each sample. Here 0 is background, 1 is the turquoise material, and 2 is the orange material. Extract each material’s boundary and check where it falls in image coordinates. [Knee intensity example](./first-pipeline)

![A turquoise and an orange triangulated shell enclose two separate blocks of labeled image samples.](/learn/figures/label-surfaces.webp)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

The script generates its image with NumPy, prints the x bounds, and opens a scientific view. Use a VTK build that accepts `contour_values` and `input_arrays` on `vtkDiscreteFlyingEdges3D`. For the December 6 wheel, use the filter and camera changes below. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/label-surfaces-express.py')" download>Download label-surfaces-express.py</a> · <a :href="withBase('/learn/examples/label-surfaces.py')" download>Download label-surfaces.py</a>

::: code-group

```sh [VTK Express]
python label-surfaces-express.py
```

```sh [VTK pipeline]
python label-surfaces.py
```

:::

<details>
<summary>Using the December 6, 2026 nightly wheel</summary>

Inside the loop, replace the `contour = vtkDiscreteFlyingEdges3D(...)` statement with these three lines, keeping the indentation. They select the named point array for this filter and request the current material label.

```python
contour = vtkDiscreteFlyingEdges3D(compute_scalars=False)
contour.SetInputArrayToProcess(0, 0, 0, image.FIELD_ASSOCIATION_POINTS, "Label")
contour.SetValue(0, label)
```

In the VTK pipeline download, also replace the `view.camera.pose = ...` line with the three camera properties supported by that wheel.

```python
view.camera.position = (11, -16, 12)
view.camera.focal_point = (5, 3, 2)
view.camera.view_up = (0, 0, 1)
```

</details>

::: code-group

<<< @/public/learn/examples/express/label-surfaces-express.py{python} [VTK Express]

<<< @/public/learn/examples/label-surfaces.py{python} [VTK pipeline]

:::

## Read the result

The NumPy array has shape `(6, 8, 12)` in z, y, x order. Reversing the shape gives VTK its x, y, z dimensions. The `scalars` role tells the filter to read the point array named `Label`. Each call generates the shell for one integer value.

The discrete boundary lies halfway between adjacent samples with different labels. At unit spacing, material 1 occupies x indices 1 through 3, and its surface spans **0.5 to 3.5**. Material 2 occupies indices 7 through 9, and its surface spans **6.5 to 9.5**. Each representation has its own color so you can follow both materials as you rotate the view.

**Try doubling the x spacing.** Change `spacing=(1, 1, 1)` to `spacing=(2, 1, 1)`. The same labeled samples now produce surfaces spanning **1 to 7** and **13 to 19** along x. Image spacing determines the physical coordinates. [Images and NumPy in the User’s Guide](/guide/data-objects#move-an-image-from-numpy-into-vtk)

The VTK Examples catalog uses discrete contouring to extract surfaces from a larger collection of generated labels. [DiscreteFlyingEdges3D](https://examples.vtk.org/site/PythonicAPI/Modelling/DiscreteFlyingEdges3D/)

## Explore the segmented frog {#frog-anatomy}

The same filter can extract individual organs from a labeled volume. The frog image has 500 × 470 × 136 samples. Each integer identifies a tissue. Extract the skeleton (13), heart (6), and lungs (11), then give each its own representation.

![The frog skeleton frames a red heart and turquoise lungs. A second view enlarges the organs with the skeleton hidden.](/learn/figures/frog-anatomy.webp)

Download the script and extract the ZIP in the same directory. Keep the MetaImage header and its compressed voxel file together. The December 6 nightly wheel lacks the contour properties used here. <a :href="withBase('/learn/examples/express/frog-anatomy-express.py')" download>Download frog-anatomy-express.py</a> · <a :href="withBase('/learn/examples/frog-anatomy.py')" download>Download frog-anatomy.py</a> · <a :href="withBase('/learn/data/frog-tissue.zip')" download>Download frog-tissue.zip (232 KiB)</a>

::: code-group

```sh [VTK Express]
python -m zipfile -e frog-tissue.zip .
python frog-anatomy-express.py
python frog-anatomy-express.py --skeleton-opacity 0
```

```sh [VTK pipeline]
python -m zipfile -e frog-tissue.zip .
python frog-anatomy.py
python frog-anatomy.py --skeleton-opacity 0
```

:::

Close the first view before running the second command. The first frames all three tissues. The second hides the skeleton and frames the two visible organs. The heart still has **30,396 triangles** and the lungs **44,932**. Opacity and visibility belong to the representations, so changing either leaves the extracted geometry intact.

<details>
<summary>Read the frog example</summary>

::: code-group

<<< @/public/learn/examples/express/frog-anatomy-express.py{python} [VTK Express]

<<< @/public/learn/examples/frog-anatomy.py{python} [VTK pipeline]

:::

</details>

**Try isolating the heart.** Add `tissues["lungs"].visibility = False` immediately before `view.ResetCamera()`, then run with `--skeleton-opacity 0`. The view now frames the heart alone. The tissue masks come from photographed sections prepared at Lawrence Berkeley National Laboratory. [Frog dataset and tissue definitions](https://examples.vtk.org/site/PythonicAPI/Visualization/FroggieSurface/)
