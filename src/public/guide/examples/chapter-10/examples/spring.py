#!/usr/bin/env python3
"""Model a spring using rotational extrusion.

Demonstrates vtkRotationalExtrusionFilter by sweeping an octagonal
profile along a helical path to create a spring shape.
"""

from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkFiltersModeling import vtkRotationalExtrusionFilter
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create spring profile (an octagonal approximation to a disk)
points = vtkPoints()
points.InsertPoint(0, 1.0, 0.0, 0.0)
points.InsertPoint(1, 1.0732, 0.0, -0.1768)
points.InsertPoint(2, 1.25, 0.0, -0.25)
points.InsertPoint(3, 1.4268, 0.0, -0.1768)
points.InsertPoint(4, 1.5, 0.0, 0.0)
points.InsertPoint(5, 1.4268, 0.0, 0.1768)
points.InsertPoint(6, 1.25, 0.0, 0.25)
points.InsertPoint(7, 1.0732, 0.0, 0.1768)

poly = vtkCellArray()
poly.InsertNextCell(8, [0, 1, 2, 3, 4, 5, 6, 7])

profile = vtkPolyData(points=points, polys=poly)

# Extrude profile to make spring
extrude = vtkRotationalExtrusionFilter(
    resolution=360, translation=6, delta_radius=1.0,
    angle=2160.0,  # six revolutions
)
profile >> extrude

normals = vtkPolyDataNormals(feature_angle=60)
extrude >> normals

mapper = vtkPolyDataMapper()
normals >> mapper

spring = vtkActor(
    mapper=mapper,
    property=vtkProperty(
        color=(0.69, 0.77, 0.87), diffuse=0.7, specular=0.4, specular_power=20,
        backface_culling=True,
    ),
)

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(spring)
renderer.ResetCamera()

render_window.Render()
interactor.Start()
