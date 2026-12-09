#!/usr/bin/env python3
#
# This example demonstrates the use of 2D text.
#

from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkRenderingCore import (
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTextActor,
    vtkTextProperty,
)
from vtkmodules.vtkRenderingLOD import vtkLODActor

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a sphere source, mapper, and actor
sphere = vtkSphereSource()

sphere_mapper = vtkPolyDataMapper()
sphere >> sphere_mapper

sphere_actor = vtkLODActor(mapper=sphere_mapper)

# Create a scaled text actor.
# Set the text, font, justification, and properties (bold, italics, etc.).
text_actor = vtkTextActor(
    input="This is a sphere", text_scale_mode="Prop",
    display_position=(90, 50), position2=(0.6, 0.1),
    text_property=vtkTextProperty(
        font_family="Arial", font_size=18, justification="Centered",
        bold=True, italic=True, shadow=True, color=(0, 0, 1),
    ),
)

# Create the Renderer, RenderWindow, RenderWindowInteractor
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors and zoom to frame the scene.
renderer.AddViewProp(text_actor)
renderer.AddActor(sphere_actor)

renderer.ResetCamera()
renderer.active_camera.Zoom(1.5)
render_window.Render()
interactor.Start()
