# Getting Started with Python

This example uses VTK 10 to display a sphere and reveal the facets that make up its surface.

## Installation

In a virtual environment, include VTK’s development wheels when installing the package. These wheels are built from `master` and can carry a dated 9.x version while VTK 10 is in development.

```bash
python -m pip install --upgrade --pre --no-cache-dir --extra-index-url https://wheels.vtk.org vtk
```

Check the installed version, then import the scientific view used below.

```bash
python -c "from importlib.metadata import version; print(version('vtk'))"
python -c "from vtkmodules.vtkViewsScivis import vtkScivisView"
```

The development version contains `.dev` in its number. Depending on your platform and Python version, pip may select an older wheel or a stable release. If the import fails, you can run the example from a development build with Python wrapping and `ViewsScivis` enabled. [Official wheel instructions](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html) · [Build VTK from source](../guide/installation#_2-3-building-from-source)

## Your First Visualization

```python
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkViewsScivis import vtkScivisView

sphere = vtkSphereSource(radius=1, theta_resolution=32, phi_resolution=32)
view = vtkScivisView(window_title="Sphere", size=(800, 600))
surface = view.show(sphere, color="tomato", representation="surfacewithedges")
view.Start()
```

Drag to rotate the sphere. Try setting `sphere.theta_resolution = 12` before starting the view to see the effect on its geometry. Set `surface.opacity = 0.5` to change how the same geometry is drawn.

## Next Steps

- [Write your first pipeline](/learn/first-pipeline) to turn a knee scan into a triangle mesh, then [try the Pythonic examples](/learn/#pythonic-examples).
- Port an existing script or C++ example with the [Pythonic VTK migration guide](/guide/pythonic-vtk).
- Explore [PyVista](/ecosystem/pyvista) for higher-level mesh analysis and plotting.
- Try [Trame](/ecosystem/trame) for building web applications
