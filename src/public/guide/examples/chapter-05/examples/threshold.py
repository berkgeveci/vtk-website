"""Threshold a dataset to extract cells within a scalar range."""
import sys

from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkThreshold, vtkThresholdPoints
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a 3D scalar field by sampling a quadric.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)

# --- Cell-based threshold: keep cells with scalars between 0.5 and 1.0 ---
thresh = vtkThreshold(
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.5,
    upper_threshold=1.0,
)
sample >> thresh

surface = vtkGeometryFilter()
thresh >> surface

mapper1 = vtkPolyDataMapper(scalar_range=(0.5, 1.0))
surface >> mapper1

actor1 = vtkActor(mapper=mapper1)

# --- Point-based threshold: keep only points with scalars > 0.8 ---
thresh_pts = vtkThresholdPoints(
    threshold_function=vtkThresholdPoints.THRESHOLD_UPPER, upper_threshold=0.8,
)
sample >> thresh_pts

mapper2 = vtkPolyDataMapper(scalar_range=(0.8, 1.2))
thresh_pts >> mapper2

actor2 = vtkActor(mapper=mapper2, position=(2, 0, 0))

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor1)
renderer.AddActor(actor2)

render_window = vtkRenderWindow(size=(600, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
if "--non-interactive" not in sys.argv:
    interactor.Start()
