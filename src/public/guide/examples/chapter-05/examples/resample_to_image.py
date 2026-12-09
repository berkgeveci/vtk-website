"""Resample an unstructured dataset onto a regular image grid."""
import sys

from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkResampleToImage, vtkThreshold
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

# Create an unstructured grid by thresholding a sampled quadric.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)

thresh = vtkThreshold(
    input_arrays={"scalars": ("scalars", "points")},
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.5,
    upper_threshold=1.5,
)
sample >> thresh

# Resample the unstructured grid onto a uniform image grid.
resample = vtkResampleToImage(sampling_dimensions=(40, 40, 40))
thresh >> resample

# Threshold the resampled image to show only valid data.
thresh2 = vtkThreshold(
    input_arrays={"scalars": ("vtkValidPointMask", "points")},
    threshold_function=vtkThreshold.THRESHOLD_UPPER, upper_threshold=1,
)
resample >> thresh2

surface = vtkGeometryFilter()
thresh2 >> surface

mapper = vtkPolyDataMapper(scalar_range=(0.5, 1.5))
surface >> mapper

actor = vtkActor(mapper=mapper)

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
if "--non-interactive" not in sys.argv:
    interactor.Start()
