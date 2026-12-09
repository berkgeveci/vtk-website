"""Clip a volume mesh (unstructured grid) with a plane using vtkTableBasedClipDataSet."""
import os
import sys

from vtkmodules.vtkCommonDataModel import vtkPlane, vtkQuadric
from vtkmodules.vtkFiltersGeneral import vtkTableBasedClipDataSet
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

# Create a volume (vtkImageData) by sampling a quadric function.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)
sample.update()

# Clip the volume with a plane.  vtkTableBasedClipDataSet works on any
# vtkDataSet (including vtkImageData, vtkUnstructuredGrid, etc.).
plane = vtkPlane(origin=sample.output.center, normal=(1, 0, 0))

clipper = vtkTableBasedClipDataSet(clip_function=plane, value=0.0)
sample >> clipper

# Convert unstructured grid output to polydata for rendering.
surface = vtkGeometryFilter()
clipper >> surface

mapper = vtkPolyDataMapper(scalar_range=sample.output.scalar_range)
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
