#!/usr/bin/env python
"""Blend a grid pattern with a slice from a CT dataset."""

import os
import sys

from vtkmodules.vtkImagingCore import vtkImageBlend
from vtkmodules.vtkImagingSources import vtkImageGridSource
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkIOImage import vtkVolume16Reader
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# Read a single slice from the CT dataset
reader = vtkVolume16Reader(
    data_dimensions=(64, 64),
    data_byte_order="LittleEndian",
    image_range=(22, 22),
    file_prefix=os.path.join(data_dir, "headsq", "quarter"),
    data_mask=0x7FFF,
)

# Create a grid pattern
image_grid = vtkImageGridSource(
    grid_spacing=(16, 16, 0),
    grid_origin=(0, 0, 0),
    data_extent=(0, 63, 0, 63, 0, 0),
    line_value=4095,
    fill_value=0,
    data_scalar_type="UnsignedShort",
)

# Blend the grid pattern with the CT slice
blend = vtkImageBlend()
blend.SetOpacity(0, 0.5)
blend.SetOpacity(1, 0.5)
[reader, image_grid] >> blend

# Display the result
viewer = vtkImageViewer2(input_connection=blend.output_port, color_window=1000, color_level=500)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)

viewer.Render()
interactor.Initialize()
interactor.Start()
