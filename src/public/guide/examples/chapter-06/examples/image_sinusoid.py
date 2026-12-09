#!/usr/bin/env python
"""Create a sinusoidal volume, cast to unsigned char, and volume render it."""

import os
import sys

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkImagingCore import vtkImageCast
from vtkmodules.vtkImagingSources import vtkImageSinusoidSource
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkColorTransferFunction,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkVolume,
    vtkVolumeProperty,
)
from vtkmodules.vtkRenderingVolume import vtkFixedPointVolumeRayCastMapper
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkRenderingVolumeOpenGL2  # noqa: F401

# Create a sinusoidal source
sinusoid = vtkImageSinusoidSource(
    whole_extent=(0, 99, 0, 99, 0, 99),
    amplitude=63,
    direction=(1, 0, 0),
    period=25,
)

# Cast from double to unsigned char for volume rendering
cast = vtkImageCast(output_scalar_type="UnsignedChar", clamp_overflow=True)
sinusoid >> cast

# Volume rendering
mapper = vtkFixedPointVolumeRayCastMapper()
cast >> mapper

# Transfer functions
color_tf = vtkColorTransferFunction()
color_tf.AddRGBPoint(0, 0.0, 0.0, 0.0)
color_tf.AddRGBPoint(64, 1.0, 0.0, 0.0)
color_tf.AddRGBPoint(128, 1.0, 1.0, 0.0)
color_tf.AddRGBPoint(255, 1.0, 1.0, 1.0)

opacity_tf = vtkPiecewiseFunction()
opacity_tf.AddPoint(0, 0.0)
opacity_tf.AddPoint(64, 0.2)
opacity_tf.AddPoint(128, 0.5)
opacity_tf.AddPoint(255, 1.0)

volume_property = vtkVolumeProperty(color=color_tf, scalar_opacity=opacity_tf, shade=False)

volume = vtkVolume(mapper=mapper, property=volume_property)

# Outline bounding box
outline = vtkOutlineFilter()
cast >> outline

outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper

outline_actor = vtkActor(mapper=outline_mapper)

# Rendering
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddVolume(volume)
renderer.AddActor(outline_actor)
renderer.ResetCamera()

interactor.Initialize()
render_window.Render()
interactor.Start()
