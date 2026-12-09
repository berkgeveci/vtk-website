#!/usr/bin/env python
"""Perform XOR boolean logic on two ellipsoid images."""

import os
import sys

from vtkmodules.util.execution_model import select_ports
from vtkmodules.vtkImagingMath import vtkImageLogic
from vtkmodules.vtkImagingSources import vtkImageEllipsoidSource
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create two overlapping ellipsoid images
sphere1 = vtkImageEllipsoidSource(center=(95, 100, 0), radius=(70, 70, 70))

sphere2 = vtkImageEllipsoidSource(center=(161, 100, 0), radius=(70, 70, 70))

# Perform XOR operation
xor = vtkImageLogic(output_true_value=150, operation="Xor")
sphere1 >> xor
sphere2 >> select_ports(1, xor)

# Display the result
viewer = vtkImageViewer2(input_connection=xor.output_port, color_window=255, color_level=127.5)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)

viewer.Render()
interactor.Initialize()
interactor.Start()
