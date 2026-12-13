<script setup>
import { withBase } from 'vitepress'
</script>

# Write your first pipeline

A scan stores an intensity at each point of a 3D grid. To draw a surface through the knee, find where the intensity crosses 77.5 between neighboring points. A contour filter interpolates those crossings and connects them into triangles. The result is a mesh you can inspect before opening a window.

This lesson uses Pythonic VTK. If you know calls like `SetInputConnection()`, you can compare a complete pipeline in C++, classic Python and Pythonic VTK side by side. [Pythonic VTK in the User’s Guide](/guide/pythonic-vtk#translate-one-complete-pipeline)

![An ivory isosurface through the knee, with a blue box marking the bounds of the scan.](/learn/figures/knee-isosurface.webp)

## Run the example

Use a Python environment with `vtkScivisView`. Download the script and scan into the same directory and run the command there. The scan is the resampled Visible Woman knee volume used in the browser examples. [Python installation](/getting-started/python#installation) · [About the scan](/showcases/knee)

<a :href="withBase('/learn/examples/knee-isosurface.py')" download>Download knee-isosurface.py</a> · <a :href="withBase('/whats-new/knee-scan.vti')" download>Download knee-scan.vti (2.4 MB)</a>

```sh
python knee-isosurface.py
```

You should see `315,106 triangles` in the terminal. Drag in the window to rotate the surface. The following three blocks are the script in execution order.

## Connect a reader and a filter

<<< @/public/learn/examples/knee-isosurface.py#pipeline{python}

The XML reader produces `vtkImageData`. This scan has one point-data array, `Intensity`, which supplies the scalars for the contour filter. The `>>` operator connects the reader’s output to the filter’s input. VTK can now request data from the reader whenever the filter needs it.

## Ask for the mesh

<<< @/public/learn/examples/knee-isosurface.py#inspect{python}

Calling `surface()` runs the pipeline you built with `reader >> contour` and returns a `vtkPolyData` made of triangles. You can inspect the mesh now and call the same pipeline again after changing the isovalue. [Connect algorithms or pass data](/guide/pythonic-vtk#connect-algorithms-or-pass-data)

## Show two branches in one view

<<< @/public/learn/examples/knee-isosurface.py#display{python}

The reader feeds two filters. One extracts the knee surface and the other outlines the image bounds. Each `show()` creates a representation in the same view. The ivory color belongs to the surface representation. The isovalue belongs to the contour filter and determines which triangles exist. [Translate a rendering example from C++ to Pythonic VTK](/guide/pythonic-vtk#translate-a-rendering-example)

## Change the isovalue

To inspect the effect on the mesh, insert this loop before the view setup in the script. To see the surface change inside a notebook, follow [Render a VTK pipeline in Jupyter](./jupyter).

```python
for level in (77.5, 100, 255):
    contour.contour_values = [level]
    mesh = surface()
    print(level, mesh.number_of_polys)
```

| Isovalue | Triangles from this scan |
| ---: | ---: |
| 77.5 | 315,106 |
| 100 | 134,243 |
| 255 | 0 |

The last value is above the maximum intensity in the file, so the result is an empty mesh. Set `contour.contour_values = [77.5]` before running the display block to see the original surface. You can use the same pipeline for each value.

To start the example gallery, build a spring and change the number of triangles around its wire. [Turn a spring’s centerline into a tube](./spring-tube)

To send a filter’s output to a file as well as a view, try [Slice a surface and save the curves](./torus-section).
