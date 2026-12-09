"""Use vtkArrayCalculator to compute derived quantities from data arrays."""
import sys

from vtkmodules.vtkFiltersCore import vtkElevationFilter
from vtkmodules.vtkFiltersCore import vtkArrayCalculator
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

# Create a plane with elevation scalars.
plane = vtkPlaneSource(resolution=(40, 40))

elevation = vtkElevationFilter(low_point=(0, 0, 0), high_point=(0, 1, 0), scalar_range=(0, 1))
plane >> elevation

# Compute a derived scalar: sin(Elevation * pi)
calc = vtkArrayCalculator(
    attribute_type="PointData", function="sin(Elevation * 3.14159265)",
    result_array_name="SineElevation",
)
elevation >> calc
calc.AddScalarArrayName("Elevation")

mapper = vtkPolyDataMapper(scalar_mode="UsePointFieldData", scalar_range=(0, 1))
calc >> mapper
mapper.SelectColorArray("SineElevation")

actor = vtkActor(mapper=mapper)

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
if "--non-interactive" not in sys.argv:
    interactor.Start()
