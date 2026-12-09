#!/usr/bin/env python
"""Draw various primitives on a blank canvas using vtkImageCanvasSource2D."""

import os
import sys

from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create a 512x512 canvas
canvas = vtkImageCanvasSource2D(
    scalar_type="UnsignedChar", extent=(0, 511, 0, 511, 0, 0), draw_color=86,
)

# Draw various primitives
canvas.FillBox(0, 511, 0, 511)
canvas.draw_color = 0
canvas.FillTube(500, 20, 30, 400, 5)
canvas.draw_color = 255
canvas.DrawSegment(10, 20, 500, 510)
canvas.draw_color = 0
canvas.DrawCircle(400, 350, 80.0)
canvas.draw_color = 255
canvas.FillPixel(450, 350)
canvas.draw_color = 170
canvas.FillTriangle(100, 100, 300, 150, 150, 300)

# Display the result
viewer = vtkImageViewer2(input_connection=canvas.output_port, color_window=256, color_level=127.5)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)

viewer.Render()
interactor.Initialize()
interactor.Start()
