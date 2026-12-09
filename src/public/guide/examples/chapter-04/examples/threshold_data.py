"""Threshold a sampled implicit function to extract cells within a scalar range."""
import os
import sys

from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkThreshold
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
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

# Create a quadric implicit function and sample it on a 3D grid.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)

# Threshold: keep only cells whose scalar value is between 0.5 and 1.0.
thresh = vtkThreshold(
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.5,
    upper_threshold=1.0,
)
sample >> thresh

# Convert the unstructured grid output to polydata for rendering.
surface = vtkGeometryFilter()
thresh >> surface

mapper = vtkPolyDataMapper(scalar_range=(0.5, 1.0))
surface >> mapper

actor = vtkActor(mapper=mapper)

# Render
renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
