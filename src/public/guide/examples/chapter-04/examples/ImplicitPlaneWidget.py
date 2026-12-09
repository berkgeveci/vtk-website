#!/usr/bin/env python3
#
# This example demonstrates how to use the vtkImplicitPlaneWidget to clip
# an object. A "mace" is created from a sphere and cone glyphs located at
# the sphere points and oriented in the direction of the sphere normals.
# The mace is clipped with a plane that separates it into two parts, one
# of which is colored green.
#

from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkClipPolyData, vtkGlyph3D
from vtkmodules.vtkFiltersSources import vtkConeSource, vtkSphereSource
from vtkmodules.vtkInteractionWidgets import vtkImplicitPlaneWidget
from vtkmodules.vtkRenderingCore import (
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
from vtkmodules.vtkRenderingLOD import vtkLODActor

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a mace out of filters.
sphere = vtkSphereSource()
cone = vtkConeSource()

glyph = vtkGlyph3D(
    source_connection=cone.output_port, vector_mode="UseNormal", scale_mode="ScaleByVector",
    scale_factor=0.25,
)
sphere >> glyph

# The sphere and spikes are appended into a single polydata.
# This just makes things simpler to manage.
apd = vtkAppendPolyData()
glyph >> apd
sphere >> apd

mace_mapper = vtkPolyDataMapper()
apd >> mace_mapper

mace_actor = vtkLODActor(mapper=mace_mapper, visibility=True)

# This portion of the code clips the mace with the vtkPlane
# implicit function. The clipped region is colored green.
plane = vtkPlane()

clipper = vtkClipPolyData(clip_function=plane, inside_out=True)
apd >> clipper

select_mapper = vtkPolyDataMapper()
clipper >> select_mapper

select_actor = vtkLODActor(
    mapper=select_mapper, property=vtkProperty(color=(0, 1, 0)), visibility=False,
    scale=(1.01, 1.01, 1.01),
)

# Create the RenderWindow, Renderer and both Actors
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Associate the plane widget with the interactor
plane_widget = vtkImplicitPlaneWidget(
    interactor=interactor,
    place_factor=1.25,
    input_connection=glyph.output_port,
)
plane_widget.PlaceWidget()


def my_callback(obj, event):
    obj.GetPlane(plane)
    select_actor.visibility = True


plane_widget.AddObserver("InteractionEvent", my_callback)

renderer.AddActor(mace_actor)
renderer.AddActor(select_actor)

render_window.Render()

# Enable the widget by pressing 'i'
interactor.Start()
