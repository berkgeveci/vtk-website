"""Cut an unstructured grid with multiple planes and display the cross-sections."""
import os
import sys

from vtkmodules.vtkCommonDataModel import vtkPlane, vtkQuadric
from vtkmodules.vtkFiltersCore import vtkCutter, vtkAppendPolyData
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a volume dataset by sampling a quadric function.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(40, 40, 40),
    implicit_function=quadric,
    compute_normals=False,
)
sample.update()

center = sample.output.center

# Cut with three orthogonal planes passing through the center.
append = vtkAppendPolyData()

for normal in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
    plane = vtkPlane(origin=center, normal=normal)

    cutter = vtkCutter(cut_function=plane)
    sample >> cutter
    cutter >> append

mapper = vtkPolyDataMapper(scalar_range=sample.output.scalar_range)
append >> mapper

actor = vtkActor(mapper=mapper)

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
