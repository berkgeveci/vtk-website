"""Compare geometric and volumetric shading with colored lights.

Renders a geometric sphere (right) and a volumetric sphere (left) with
the same lighting coefficients and three colored lights (red, green, blue)
to show that volume rendering can reproduce geometric shading.

See Chapter 7, Section 7.8.
"""

import os

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkIOImage import vtkSLCReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkLight,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkVolume,
    vtkVolumeProperty,
)
from vtkmodules.vtkRenderingVolume import vtkFixedPointVolumeRayCastMapper

import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkRenderingVolumeOpenGL2  # noqa: F401

# --- Geometric sphere (right side) ---
sphere = vtkSphereSource(radius=20, center=(70, 25, 25), theta_resolution=50, phi_resolution=50)

mapper = vtkPolyDataMapper()
sphere >> mapper

actor = vtkActor(
    mapper=mapper,
    property=vtkProperty(
        color=(1, 1, 1), ambient=0.1, diffuse=0.7, specular=0.7, specular_power=70.0,
    ),
)

# --- Volumetric sphere (left side) ---
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
reader = vtkSLCReader(file_name=os.path.join(data_dir, "sphere.slc"))

# Constant white transfer function for color (grayscale 1.0 = white)
color_transfer_function = vtkPiecewiseFunction()
color_transfer_function.AddSegment(0, 1.0, 255, 1.0)

# Smooth opacity ramp allows trilinear interpolation to produce a
# smooth surface on the coarse 50^3 grid
opacity_transfer_function = vtkPiecewiseFunction()
opacity_transfer_function.AddPoint(0, 0.0)
opacity_transfer_function.AddPoint(40, 0.0)
opacity_transfer_function.AddPoint(80, 1.0)
opacity_transfer_function.AddPoint(255, 1.0)

# Make the volume property match the geometric one
volume_property = vtkVolumeProperty(
    color=color_transfer_function,
    scalar_opacity=opacity_transfer_function,
    shade=True,
    interpolation_type="Linear",
    diffuse=0.7,
    ambient=0.1,
    specular=0.7,
    specular_power=70.0,
)

volume_mapper = vtkFixedPointVolumeRayCastMapper(
    sample_distance=0.25, auto_adjust_sample_distances=False,
)
reader >> volume_mapper

volume = vtkVolume(mapper=volume_mapper, property=volume_property)

# --- Rendering setup ---
renderer = vtkRenderer(background=(0.1, 0.1, 0.2))
render_window = vtkRenderWindow(size=(1200, 800), window_name="Shading Comparison")
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddVolume(volume)
renderer.AddActor(actor)

# Create red, green, and blue lights
red_light = vtkLight(
    color=(1, 0, 0),
    position=(1000, 25, 25),
    focal_point=(25, 25, 25),
    intensity=1.5,
)

green_light = vtkLight(
    color=(0, 1, 0),
    position=(25, 1000, 25),
    focal_point=(25, 25, 25),
    intensity=1.5,
)

blue_light = vtkLight(
    color=(0, 0, 1),
    position=(25, 25, 1000),
    focal_point=(25, 25, 25),
    intensity=1.5,
)

renderer.AddLight(red_light)
renderer.AddLight(green_light)
renderer.AddLight(blue_light)

renderer.ResetCamera()

render_window.Render()
interactor.Start()
