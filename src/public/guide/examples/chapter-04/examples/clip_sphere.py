"""Clip a sphere with a plane, showing the clipped and remaining portions."""
import sys

from vtkmodules.util.execution_model import select_ports
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkClipPolyData
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a sphere source.
sphere = vtkSphereSource(theta_resolution=30, phi_resolution=30)

# Define a clip plane through the origin.
plane = vtkPlane(origin=(0, 0, 0), normal=(1, 0, 0))

# Clip the sphere; generate the clipped-away output too.
clipper = vtkClipPolyData(clip_function=plane, generate_clipped_output=True)
sphere >> clipper

# The kept portion (solid).
kept_mapper = vtkPolyDataMapper()
clipper >> kept_mapper

kept_actor = vtkActor(mapper=kept_mapper, property=vtkProperty(color=(0.26, 0.44, 0.56)))

# The clipped-away portion (wireframe).
clipped_mapper = vtkPolyDataMapper()
select_ports(clipper, 1) >> clipped_mapper

clipped_actor = vtkActor(
    mapper=clipped_mapper,
    property=vtkProperty(representation="Wireframe", color=(0.8, 0.8, 0.8)),
)

# Render
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
renderer.AddActor(kept_actor)
renderer.AddActor(clipped_actor)

render_window = vtkRenderWindow(size=(400, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
