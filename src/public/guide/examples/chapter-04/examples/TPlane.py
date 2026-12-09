#!/usr/bin/env python3
#
# This simple example shows how to do basic texture mapping.
#

import os

from vtkmodules.vtkFiltersSources import vtkPlaneSource
from vtkmodules.vtkIOImage import vtkBMPReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTexture,
)

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Load in the texture map. A texture is any unsigned char image. If it
# is not of this type, you will have to map it through a lookup table
# or by using vtkImageShiftScale.
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
bmp_reader = vtkBMPReader(file_name=os.path.join(data_dir, "masonry.bmp"))

a_texture = vtkTexture(interpolate=True)
bmp_reader >> a_texture

# Create a plane source and actor. The vtkPlaneSource generates
# texture coordinates.
plane = vtkPlaneSource()
plane_mapper = vtkPolyDataMapper()
plane >> plane_mapper

plane_actor = vtkActor(mapper=plane_mapper, texture=a_texture)

# Create the RenderWindow, Renderer and both Actors
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderer.
renderer.AddActor(plane_actor)

# Render the image
render_window.Render()

renderer.ResetCamera()
camera = renderer.active_camera
camera.Elevation(-30)
camera.Roll(-20)
renderer.ResetCameraClippingRange()
render_window.Render()
interactor.Start()
