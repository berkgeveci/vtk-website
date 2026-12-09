#!/usr/bin/env python3
#
# This example demonstrates the use of vtkScalarBarActor to create a
# color-coded key that relates color values to numerical data values.
#

import os

from vtkmodules.vtkCommonColor import vtkNamedColors
from vtkmodules.vtkFiltersCore import vtkElevationFilter
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkRenderingAnnotation import vtkScalarBarActor
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingFreeType  # noqa: F401

# Create a sphere and apply an elevation filter to generate scalar
# data. The elevation filter colors the sphere from bottom to top.
sphere = vtkSphereSource(theta_resolution=32, phi_resolution=32)

elevation = vtkElevationFilter(low_point=(0, -0.5, 0), high_point=(0, 0.5, 0))
sphere >> elevation

# Create the mapper. The mapper will use the elevation scalars to
# color the sphere via a lookup table.
mapper = vtkPolyDataMapper()
elevation >> mapper

actor = vtkActor(mapper=mapper)

# Create a scalar bar to display the color legend. Reference the
# mapper's lookup table so the colors and range match.
scalar_bar = vtkScalarBarActor(
    lookup_table=mapper.lookup_table, title="Elevation", orientation="Horizontal",
    position=(0.1, 0.01), width=0.8, height=0.17,
)

# Create the Renderer, RenderWindow, and RenderWindowInteractor
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderer
renderer.AddActor(actor)
renderer.AddViewProp(scalar_bar)

renderer.ResetCamera()
render_window.Render()
interactor.Start()
