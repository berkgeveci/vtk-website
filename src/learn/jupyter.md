<script setup>
import { withBase } from 'vitepress'
</script>

# Render a VTK pipeline in Jupyter

Extract a surface from a knee scan, rotate it in the notebook, then change the isovalue and compare the two surfaces. VTK computes the mesh and renders it offscreen in the Python kernel. Trame streams the resulting images into the cell and sends your mouse gestures back to VTK.

## Start JupyterLab

The notebook uses `vtkScivisView` to display the knee. Follow the [Python installation instructions](/getting-started/python#installation) for a build with this class. With VTK 9.7, you can run the same notebook by replacing the view setup with the [render-window cell in the VTK reference](https://docs.vtk.org/en/latest/getting_started/using_jupyter.html#use-a-render-window). In the environment you’ll use for the kernel, install JupyterLab and the trame packages.

```sh
python -m pip install jupyterlab trame trame-vtk
```

<a :href="withBase('/learn/examples/knee-jupyter.zip')" download>Download the knee notebook, viewer helper and scan (ZIP)</a>. Extract the three files into one directory. The notebook imports <a :href="withBase('/learn/examples/vtk_view.py')" download>vtk_view.py</a> from beside it and reads the scan by filename.

From that directory, launch JupyterLab.

```sh
python -m jupyterlab knee-jupyter.ipynb
```

Select the Python kernel from that environment and run the cells in order with **Shift+Enter**. The first code cell connects the reader to a contour filter and prints `315,106 triangles` at an isovalue of 77.5. The next adds the surface and the scan outline to a `vtkScivisView`. These are the same two representations used in [Write your first pipeline](./first-pipeline#show-two-branches-in-one-view).

## Display the view in a cell

Pass your `vtkScivisView` to the example’s `Viewer` helper as the last expression in a cell. JupyterLab displays the result. The helper switches the view’s window to offscreen rendering and draws the first frame.

```python
from vtk_view import Viewer

Viewer(view)
```

Drag the knee to rotate it and scroll to zoom. Leave it at an angle where you can see the outline. Your next cell has access to the same VTK camera, representations and pipeline.

::: details How the trame helper works
`Viewer` embeds the scientific view’s current render window in a trame `VtkRemoteView`. It also accepts a `vtkRenderWindow` directly. Once the window finishes a render, its `EndEvent` observer schedules a frame for Jupyter. Several renders before the kernel returns to the event loop share one frame. The helper suppresses another notification while trame captures that frame. If you replace the scientific view’s render window, rerun the display cell to attach to the new window. [VTK + trame + Jupyter = magic](https://www.kitware.com/vtk-trame-jupyter-magic/)

<<< @/public/learn/examples/vtk_view.py{python}
:::

## Refresh the surface

```python
contour.contour_values = [100]
mesh = surface()
view.Render()
print(f"{mesh.number_of_polys:,} triangles")
```

Look back at the existing 3D output. The knee surface has changed and the count is now `134,243 triangles`. Calling `surface()` gives you the mesh to inspect. Calling `view.Render()` updates the representations and refreshes the notebook output from your current camera angle. Set the value back to `77.5` and rerun just this cell to compare.

![Two frames from the notebook showing the surface at 77.5 on the left and the gaps that open at 100 on the right. The blue scan outline stays fixed.](/learn/figures/knee-jupyter-isovalues.webp)

At 77.5 (left), the upper part of the surface is nearly continuous. At 100 (right), gaps open in it while the blue scan outline stays fixed.

If you run Jupyter on a remote host, the browser also needs a route to the trame server. The trame Jupyter extension can carry the images over the existing Jupyter connection. [Set up the trame Jupyter extension](https://kitware.github.io/trame/guide/jupyter/extension.html)
