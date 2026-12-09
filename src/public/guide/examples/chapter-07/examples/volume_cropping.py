"""Demonstrate volume cropping using cropping region planes.

Reads the iron protein dataset and renders it with cropping enabled,
showing only a subvolume defined by six axis-aligned planes.

See Chapter 7, Section 7.10.
"""

import os

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkIOLegacy import vtkStructuredPointsReader
from vtkmodules.vtkRenderingCore import (
    vtkColorTransferFunction,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkVolume,
    vtkVolumeProperty,
)
from vtkmodules.vtkRenderingVolume import vtkGPUVolumeRayCastMapper

import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkRenderingVolumeOpenGL2  # noqa: F401

# Read the iron protein dataset
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
reader = vtkStructuredPointsReader(file_name=os.path.join(data_dir, "ironProt.vtk"))

# Create transfer functions
opacity_transfer_function = vtkPiecewiseFunction()
opacity_transfer_function.AddPoint(20, 0.0)
opacity_transfer_function.AddPoint(255, 0.2)

color_transfer_function = vtkColorTransferFunction()
color_transfer_function.AddRGBPoint(0.0, 0.0, 0.0, 0.0)
color_transfer_function.AddRGBPoint(64.0, 1.0, 0.0, 0.0)
color_transfer_function.AddRGBPoint(128.0, 0.0, 0.0, 1.0)
color_transfer_function.AddRGBPoint(192.0, 0.0, 1.0, 0.0)
color_transfer_function.AddRGBPoint(255.0, 0.0, 0.2, 0.0)

volume_property = vtkVolumeProperty(
    color=color_transfer_function,
    scalar_opacity=opacity_transfer_function,
)

# Create the mapper with cropping enabled
xmin, xmax = 10.0, 50.0
ymin, ymax = 0.0, 33.0
zmin, zmax = 21.0, 47.0

volume_mapper = vtkGPUVolumeRayCastMapper(
    cropping=True, cropping_region_planes=(xmin, xmax, ymin, ymax, zmin, zmax),
    cropping_region_flags="SubVolume",
)
reader >> volume_mapper

# Create the volume
volume = vtkVolume(mapper=volume_mapper, property=volume_property)

# Standard rendering setup
renderer = vtkRenderer(background=(0.2, 0.2, 0.2))
render_window = vtkRenderWindow(size=(800, 800), window_name="Volume Cropping")
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddVolume(volume)
renderer.ResetCamera()

render_window.Render()
interactor.Start()
