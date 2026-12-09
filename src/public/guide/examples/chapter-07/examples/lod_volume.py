"""Demonstrate vtkLODProp3D with multiple volume rendering techniques.

Creates a vtkLODProp3D with three levels of detail:
  - Low resolution: GPU ray casting on downsampled data
  - Medium resolution: GPU ray casting on full data
  - High resolution: fixed-point (software) ray casting on full data

The LOD prop automatically selects the appropriate level based on
the allocated rendering time.

See Chapter 7, Section 7.21.
"""

import os

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkImagingCore import vtkImageResample
from vtkmodules.vtkIOLegacy import vtkStructuredPointsReader
from vtkmodules.vtkRenderingCore import (
    vtkColorTransferFunction,
    vtkLODProp3D,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkVolumeProperty,
)
from vtkmodules.vtkRenderingVolume import (
    vtkFixedPointVolumeRayCastMapper,
    vtkGPUVolumeRayCastMapper,
)

import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkRenderingVolumeOpenGL2  # noqa: F401

# Read the iron protein dataset
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
reader = vtkStructuredPointsReader(file_name=os.path.join(data_dir, "ironProt.vtk"))

# Resample the data at half resolution for the low-res LOD
resampler = vtkImageResample(magnification_factors=(0.5, 0.5, 0.5))
reader >> resampler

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

# Low-res LOD: GPU ray casting on downsampled data
lowres_mapper = vtkGPUVolumeRayCastMapper()
resampler >> lowres_mapper

# Medium-res LOD: GPU ray casting on full data
medres_mapper = vtkGPUVolumeRayCastMapper()
reader >> medres_mapper

# High-res LOD: software ray casting on full data
hires_mapper = vtkFixedPointVolumeRayCastMapper()
reader >> hires_mapper

# Create the LOD prop with three levels
volume_lod = vtkLODProp3D()
volume_lod.AddLOD(lowres_mapper, volume_property, 0.0)
volume_lod.AddLOD(medres_mapper, volume_property, 0.0)
volume_lod.AddLOD(hires_mapper, volume_property, 0.0)

# Standard rendering setup
renderer = vtkRenderer(background=(0.2, 0.2, 0.2))
render_window = vtkRenderWindow(size=(800, 800), window_name="LOD Volume Rendering")
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddVolume(volume_lod)
renderer.ResetCamera()

render_window.Render()
interactor.Start()
