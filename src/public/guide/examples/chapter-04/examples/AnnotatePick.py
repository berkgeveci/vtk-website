#!/usr/bin/env python3
#
# This example demonstrates cell picking using vtkCellPicker. It displays
# the results of picking using a vtkTextMapper.
#

from vtkmodules.vtkFiltersSources import vtkConeSource, vtkSphereSource
from vtkmodules.vtkFiltersCore import vtkGlyph3D
from vtkmodules.vtkRenderingCore import (
    vtkActor2D,
    vtkCellPicker,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTextMapper,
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

# Create the spikes by glyphing the sphere with a cone. Create the mapper
# and actor for the glyphs.
cone = vtkConeSource()

glyph = vtkGlyph3D(
    source_connection=cone.output_port, vector_mode="UseNormal", scale_mode="ScaleByVector",
    scale_factor=0.25,
)
sphere >> glyph

spike_mapper = vtkPolyDataMapper()
glyph >> spike_mapper

spike_actor = vtkLODActor(mapper=spike_mapper)

# Create a cell picker.
picker = vtkCellPicker()

# Create a text mapper and actor to display the results of picking.
text_mapper = vtkTextMapper(
    text_property=vtkTextProperty(
        font_family="Arial", font_size=10, bold=True, shadow=True, color=(1, 0, 0),
    ),
)

text_actor = vtkActor2D(visibility=False, mapper=text_mapper)

# Create the Renderer, RenderWindow, and RenderWindowInteractor
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window, picker=picker)

# Add the actors to the renderer.
renderer.AddViewProp(text_actor)
renderer.AddActor(sphere_actor)
renderer.AddActor(spike_actor)

# Get the camera and zoom in closer to the image.
renderer.ResetCamera()
renderer.active_camera.Zoom(1.4)


# Create a callback to annotate the pick.
def annotate_pick(obj, event):
    if picker.cell_id < 0:
        text_actor.visibility = False
    else:
        sel_pt = picker.selection_point
        pick_pos = picker.pick_position
        text_mapper.input = f"({pick_pos[0]:.6g}, {pick_pos[1]:.6g}, {pick_pos[2]:.6g})"
        text_actor.position = (sel_pt[0], sel_pt[1])
        text_actor.visibility = True
    render_window.Render()


picker.AddObserver("EndPickEvent", annotate_pick)

interactor.Initialize()
render_window.Render()

# Pick the cell at this location.
picker.Pick(85, 126, 0, renderer)

interactor.Start()
