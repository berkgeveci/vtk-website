#!/usr/bin/env python3
#
# This example demonstrates the use of vtkVectorText and vtkFollower.
# vtkVectorText is used to create 3D annotation. vtkFollower is used to
# position the 3D text and to ensure that the text always faces the
# renderer's active camera (i.e., the text is always readable).
#

from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkFollower,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
from vtkmodules.vtkRenderingFreeType import vtkVectorText

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create simple axes using cones pointing in x, y, z directions
# X axis (red)
x_cone = vtkConeSource(
    resolution=20,
    height=0.5,
    radius=0.05,
    direction=(1, 0, 0),
    center=(0.25, 0, 0),
)
x_mapper = vtkPolyDataMapper()
x_cone >> x_mapper
x_actor = vtkActor(mapper=x_mapper, property=vtkProperty(color=(1, 0, 0)))

# Y axis (green)
y_cone = vtkConeSource(
    resolution=20,
    height=0.5,
    radius=0.05,
    direction=(0, 1, 0),
    center=(0, 0.25, 0),
)
y_mapper = vtkPolyDataMapper()
y_cone >> y_mapper
y_actor = vtkActor(mapper=y_mapper, property=vtkProperty(color=(0, 1, 0)))

# Z axis (blue)
z_cone = vtkConeSource(
    resolution=20,
    height=0.5,
    radius=0.05,
    direction=(0, 0, 1),
    center=(0, 0, 0.25),
)
z_mapper = vtkPolyDataMapper()
z_cone >> z_mapper
z_actor = vtkActor(mapper=z_mapper, property=vtkProperty(color=(0, 0, 1)))

# Create the 3D text and the associated mapper and follower (a type of
# actor). Position the text so it is displayed over the origin of the axes.
a_text = vtkVectorText(text="Origin")

text_mapper = vtkPolyDataMapper()
a_text >> text_mapper

text_actor = vtkFollower(mapper=text_mapper, scale=(0.2, 0.2, 0.2))
text_actor.AddPosition(0, -0.1, 0)

# Create the Renderer, RenderWindow, and RenderWindowInteractor.
renderer = vtkRenderer()
render_window = vtkRenderWindow()
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderer.
renderer.AddActor(x_actor)
renderer.AddActor(y_actor)
renderer.AddActor(z_actor)
renderer.AddActor(text_actor)

# Zoom in closer.
renderer.ResetCamera()
renderer.active_camera.Zoom(1.6)

# Reset the clipping range of the camera; set the camera of the follower;
# render.
renderer.ResetCameraClippingRange()
text_actor.camera = renderer.active_camera
render_window.Render()
interactor.Start()
