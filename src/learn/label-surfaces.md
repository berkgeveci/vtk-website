<script setup>
import { withBase } from 'vitepress'
</script>

# Extract surfaces from a labeled image

In the knee pipeline, intensity changes continuously through a scan. In a segmentation, an integer identifies the material at each sample. Here 0 is background, 1 is the turquoise material, and 2 is the orange material. Extract each material’s boundary and check where it falls in image coordinates. [Knee intensity example](./first-pipeline)

![A turquoise and an orange triangulated shell enclose two separate blocks of labeled image samples.](/learn/figures/label-surfaces.webp)

## Run it

The script generates its image with NumPy, prints the x bounds, and opens a scientific view. Use a VTK build that accepts `contour_values` and `input_arrays` on `vtkDiscreteFlyingEdges3D`. The December 6 nightly can run it with the adjustment below. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/label-surfaces.py')" download>Download label-surfaces.py</a>

```sh
python label-surfaces.py
```

<details>
<summary>Using the December 6, 2026 nightly wheel</summary>

Inside the loop, replace the `contour = vtkDiscreteFlyingEdges3D(...)` statement with these three lines, keeping the indentation. They select the named point array for this filter and request the current material label.

```python
contour = vtkDiscreteFlyingEdges3D(compute_scalars=False)
contour.SetInputArrayToProcess(0, 0, 0, image.FIELD_ASSOCIATION_POINTS, "Label")
contour.SetValue(0, label)
```

</details>

<<< @/public/learn/examples/label-surfaces.py{python}

## Read the result

The NumPy array has shape `(6, 8, 12)` in z, y, x order. Reversing the shape gives VTK its x, y, z dimensions. The `scalars` role tells the filter to read the point array named `Label`. Each call generates the shell for one integer value.

The discrete boundary lies halfway between adjacent samples with different labels. At unit spacing, material 1 occupies x indices 1 through 3, and its surface spans **0.5 to 3.5**. Material 2 occupies indices 7 through 9, and its surface spans **6.5 to 9.5**. Each representation has its own color so you can follow both materials as you rotate the view.

**Try doubling the x spacing.** Change `spacing=(1, 1, 1)` to `spacing=(2, 1, 1)`. The same labeled samples now produce surfaces spanning **1 to 7** and **13 to 19** along x. Image spacing determines the physical coordinates. [Images and NumPy in the User’s Guide](/guide/data-objects#move-an-image-from-numpy-into-vtk)

The VTK Examples catalog uses discrete contouring to extract surfaces from a larger collection of generated labels. [DiscreteFlyingEdges3D](https://examples.vtk.org/site/PythonicAPI/Modelling/DiscreteFlyingEdges3D/)
