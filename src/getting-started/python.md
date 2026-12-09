# Getting Started with Python

This example uses VTK 10 to display a sphere and reveal the facets that make up its surface.

## Installation

Use the Python environment for your VTK 10 build, or install a VTK 10 wheel for your platform in a virtual environment.

```bash
python -m pip install "vtk>=10" numpy
```

To check that your interpreter has the scientific view used below, run `python -c "from vtkmodules.vtkViewsScivis import vtkScivisView"`. The installation chapter covers configuring a source build with Python wrapping. [VTK installation](../guide/installation)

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

- Explore the [User's Guide](/guide/) for in-depth tutorials
- Browse [examples](https://examples.vtk.org) for more Python code
- Consider [PyVista](/ecosystem/pyvista) for a more Pythonic API
- Try [Trame](/ecosystem/trame) for building web applications
