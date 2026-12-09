#!/usr/bin/env python
"""Manually create vtkPolyData with a triangle strip (Section 5.2)."""
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Define eight points for a triangle strip.
points = vtkPoints()
points.InsertPoint(0, 0.0, 0.0, 0.0)
points.InsertPoint(1, 0.0, 1.0, 0.0)
points.InsertPoint(2, 1.0, 0.0, 0.0)
points.InsertPoint(3, 1.0, 1.0, 0.0)
points.InsertPoint(4, 2.0, 0.0, 0.0)
points.InsertPoint(5, 2.0, 1.0, 0.0)
points.InsertPoint(6, 3.0, 0.0, 0.0)
points.InsertPoint(7, 3.0, 1.0, 0.0)

# Build the strip cell.
strips = vtkCellArray()
strips.InsertNextCell(8)
for i in range(8):
    strips.InsertCellPoint(i)

# Create the polydata.
profile = vtkPolyData(points=points, strips=strips)

mapper = vtkPolyDataMapper()
profile >> mapper

strip_actor = vtkActor(mapper=mapper, property=vtkProperty(color=(0.3800, 0.7000, 0.1600)))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow()
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(strip_actor)

iren.Initialize()
ren_win.Render()
iren.Start()
