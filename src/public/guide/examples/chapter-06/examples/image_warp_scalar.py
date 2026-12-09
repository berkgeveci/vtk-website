#!/usr/bin/env python
"""Warp an image slice by its scalar values to create a 3D surface."""

import os
import sys

from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkImageDataGeometryFilter
from vtkmodules.vtkIOImage import vtkVolume16Reader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkWindowLevelLookupTable,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# Read a single slice from the CT dataset
reader = vtkVolume16Reader(
    data_dimensions=(64, 64),
    data_byte_order="LittleEndian",
    image_range=(40, 40),
    file_prefix=os.path.join(data_dir, "headsq", "quarter"),
    data_mask=0x7FFF,
)

# Convert the image to polydata so we can warp it
geometry = vtkImageDataGeometryFilter()
reader >> geometry

# Warp the geometry by scalar values
warp = vtkWarpScalar(scale_factor=0.005)
geometry >> warp

# Use a grayscale lookup table
wl_lut = vtkWindowLevelLookupTable()

mapper = vtkPolyDataMapper(scalar_range=(0, 2000), lookup_table=wl_lut)
warp >> mapper

actor = vtkActor(mapper=mapper)

# Rendering
renderer = vtkRenderer(background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow()
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(actor)
renderer.ResetCamera()

interactor.Initialize()
render_window.Render()
interactor.Start()
