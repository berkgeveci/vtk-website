#!/usr/bin/env python
"""Compute and display the 3D gradient of a CT volume."""

import os
import sys

from vtkmodules.vtkImagingGeneral import vtkImageGradient
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkIOImage import vtkVolume16Reader
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# Read the CT dataset
reader = vtkVolume16Reader(
    data_dimensions=(64, 64),
    data_byte_order="LittleEndian",
    image_range=(1, 93),
    file_prefix=os.path.join(data_dir, "headsq", "quarter"),
    data_mask=0x7FFF,
)

# Compute the 3D gradient
gradient = vtkImageGradient(dimensionality=3)
reader >> gradient

# Display the result
viewer = vtkImageViewer2(
    input_connection=gradient.output_port,
    slice=22,
    color_window=400,
    color_level=0,
)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)

viewer.Render()
interactor.Initialize()
interactor.Start()
