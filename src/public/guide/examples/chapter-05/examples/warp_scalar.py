"""Warp a plane by its scalar elevation values to create a 3D surface."""
import sys

from vtkmodules.vtkFiltersCore import vtkElevationFilter
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersSources import vtkPlaneSource
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a plane and add scalar elevation along the Y direction.
plane = vtkPlaneSource(resolution=(40, 40))

elevation = vtkElevationFilter(low_point=(0, 0, 0), high_point=(0, 1, 0), scalar_range=(0, 1))
plane >> elevation

# Warp the plane in Z by the scalar value.
warp = vtkWarpScalar(scale_factor=0.3)
elevation >> warp

mapper = vtkPolyDataMapper(scalar_range=(0, 1))
warp >> mapper

actor = vtkActor(mapper=mapper)

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
if "--non-interactive" not in sys.argv:
    interactor.Start()
