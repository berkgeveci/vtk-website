#!/usr/bin/env python
#
# This example shows how to add an observer to a Python program.
#
# VTK uses a command/observer design pattern. That is, observers watch for
# particular events that any vtkObject (or subclass) may invoke on
# itself. For example, the vtkRenderer invokes a "StartEvent" as it begins
# to render. Here we add an observer that invokes a command when this event
# is observed.
#

import time

from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
)

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401


def my_callback(obj, event):
    print("Starting a render")


# Create the pipeline
cone = vtkConeSource(height=3.0, radius=1.0, resolution=10)

cone_mapper = vtkPolyDataMapper()
cone >> cone_mapper

cone_actor = vtkActor(mapper=cone_mapper)

renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
renderer.AddActor(cone_actor)

# Add the observer here
renderer.AddObserver("StartEvent", my_callback)

render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)

# Loop over 360 degrees and render the cone each time
for i in range(360):
    time.sleep(0.03)
    render_window.Render()
    renderer.active_camera.Azimuth(1)
