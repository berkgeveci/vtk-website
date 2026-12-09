#!/usr/bin/env python
"""Apply Gaussian smoothing to a CT volume and display a slice."""

import os
import sys

from vtkmodules.vtkImagingGeneral import vtkImageGaussianSmooth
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

# Apply 2D Gaussian smoothing
smooth = vtkImageGaussianSmooth(dimensionality=2, standard_deviations=(2, 10))
reader >> smooth

# Display the result
viewer = vtkImageViewer2(
    input_connection=smooth.output_port,
    slice=22,
    color_window=2000,
    color_level=1000,
)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)

viewer.Render()
interactor.Initialize()
interactor.Start()
