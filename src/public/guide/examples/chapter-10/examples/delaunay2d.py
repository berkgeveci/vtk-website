#!/usr/bin/env python3
"""2D Delaunay triangulation of random points.

Generates random points, triangulates them with vtkDelaunay2D, and
visualizes the result with tubes around edges and spheres at vertices.
"""

from vtkmodules.vtkCommonCore import vtkMath, vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersCore import (
    vtkDelaunay2D, vtkExtractEdges, vtkGlyph3D, vtkTubeFilter,
)
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Generate some random points
math = vtkMath()
points = vtkPoints()
for i in range(50):
    points.InsertPoint(i, math.Random(0, 1), math.Random(0, 1), 0.0)

profile = vtkPolyData(points=points)

# Perform a 2D Delaunay triangulation
delny = vtkDelaunay2D(tolerance=0.001)
profile >> delny

mesh_mapper = vtkPolyDataMapper()
delny >> mesh_mapper
mesh_actor = vtkActor(mapper=mesh_mapper, property=vtkProperty(color=(0.1, 0.2, 0.4)))

# Wrap edges in tubes
extract = vtkExtractEdges()
delny >> extract
tubes = vtkTubeFilter(radius=0.01, number_of_sides=6)
extract >> tubes

edge_mapper = vtkPolyDataMapper()
tubes >> edge_mapper
edge_actor = vtkActor(
    mapper=edge_mapper,
    property=vtkProperty(
        color=(0.2, 0.6, 0.6), specular_color=(1, 1, 1), specular=0.3, specular_power=20,
    ),
)

# Place spheres at the points
ball = vtkSphereSource(radius=0.025, theta_resolution=12, phi_resolution=12)
balls = vtkGlyph3D(source_connection=ball.output_port)
delny >> balls

ball_mapper = vtkPolyDataMapper()
balls >> ball_mapper
ball_actor = vtkActor(mapper=ball_mapper, property=vtkProperty(color=(1.0, 0.38, 0.68)))

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(ball_actor)
renderer.AddActor(edge_actor)
renderer.ResetCamera()
renderer.active_camera.Zoom(1.5)

render_window.Render()
interactor.Start()
