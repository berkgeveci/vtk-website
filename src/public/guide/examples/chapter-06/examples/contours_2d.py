#!/usr/bin/env python
"""Sample a quadric function over a volume, extract a slice, and contour it."""

import os
import sys

from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkImagingCore import vtkExtractVOI
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Quadric definition — coefficients set the shape of the implicit function
quadric = vtkQuadric(coefficients=(0.5, 1, 0.2, 0, 0.1, 0, 0, 0.2, 0, 0))

# Evaluate the quadric over a regular 30x30x30 lattice
sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)
sample.update()

# Extract a single slice from the volume
extract = vtkExtractVOI(voi=(0, 29, 0, 29, 15, 15), sample_rate=(1, 2, 3))
sample >> extract

# Contour the slice to produce 2D contour lines
contours = vtkContourFilter()
extract >> contours
contours.GenerateValues(13, 0.0, 1.2)

contour_mapper = vtkPolyDataMapper(scalar_range=(0.0, 1.2))
contours >> contour_mapper

contour_actor = vtkActor(mapper=contour_mapper)

# Create an outline of the sampled data
outline = vtkOutlineFilter()
sample >> outline

outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper

outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow()
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(contour_actor)
renderer.AddActor(outline_actor)
renderer.ResetCamera()
renderer.active_camera.Zoom(1.5)

interactor.Initialize()
render_window.Render()
interactor.Start()
