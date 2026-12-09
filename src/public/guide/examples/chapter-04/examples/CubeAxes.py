#!/usr/bin/env python3
#
# This example demonstrates the use of vtkCubeAxesActor2D to indicate
# the position in space that the camera is currently viewing. The
# vtkCubeAxesActor2D draws axes on the bounding box of the data set
# and labels the axes with x-y-z coordinates.
#

import os

from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersSources import vtkSuperquadricSource
from vtkmodules.vtkRenderingAnnotation import vtkCubeAxesActor2D
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkCamera,
    vtkLight,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTextProperty,
)
from vtkmodules.vtkRenderingLOD import vtkLODActor

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingFreeType  # noqa: F401

# Create a superquadric source and compute normals for nice shading.
superquadric = vtkSuperquadricSource(phi_resolution=32, theta_resolution=32)

normals = vtkPolyDataNormals()
superquadric >> normals

# Set up the associated mapper and actor.
mapper = vtkPolyDataMapper()
normals >> mapper
actor = vtkLODActor(mapper=mapper)

# Create a camera and set the camera parameters.
camera = vtkCamera(
    clipping_range=(1.0, 100.0),
    focal_point=(0, 0, 0),
    position=(5, 3, 3),
    view_up=(0, 1, 0),
)

# Create a light.
light = vtkLight(focal_point=(0, 0, 0), position=(5, 3, 3))

# Create the Renderers. Assign them the appropriate viewport
# coordinates, active camera, and light.
renderer = vtkRenderer(
    viewport=(0, 0, 0.5, 1.0), active_camera=camera, background=(0.1, 0.2, 0.4),
)
renderer.AddLight(light)

renderer2 = vtkRenderer(
    viewport=(0.5, 0, 1.0, 1.0), active_camera=camera, background=(0.1, 0.2, 0.4),
)
renderer2.AddLight(light)

# Create the RenderWindow and RenderWindowInteractor.
render_window = vtkRenderWindow(window_name="VTK - Cube Axes", size=(800, 800))
render_window.AddRenderer(renderer)
render_window.AddRenderer(renderer2)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderers.
renderer.AddViewProp(actor)
renderer2.AddViewProp(actor)


# Create a text property for both cube axes
tprop = vtkTextProperty(color=(1, 1, 1), shadow=True)

# Create a vtkCubeAxesActor2D. Use the outer edges of the bounding box to
# draw the axes. Add the actor to the renderer.
axes = vtkCubeAxesActor2D(
    input_connection=normals.output_port,
    camera=renderer.active_camera,
    label_format="%6.4g",
    fly_mode="OuterEdges",
    font_factor=0.8,
    axis_title_text_property=tprop,
    axis_label_text_property=tprop,
)
renderer.AddViewProp(axes)

# Create a vtkCubeAxesActor2D. Use the closest vertex to the camera to
# determine where to draw the axes. Add the actor to the renderer.
axes2 = vtkCubeAxesActor2D(
    view_prop=actor,
    camera=renderer2.active_camera,
    label_format="%6.4g",
    fly_mode="ClosestTriad",
    font_factor=0.8,
    scaling=False,
    axis_title_text_property=tprop,
    axis_label_text_property=tprop,
)
renderer2.AddViewProp(axes2)

interactor.Initialize()
render_window.Render()
interactor.Start()
