"""Morphological operations: dilation, erosion, opening, and closing."""
import sys

from vtkmodules.vtkImagingMorphological import (
    vtkImageDilateErode3D,
    vtkImageOpenClose3D,
)
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a binary test image with geometric shapes.
canvas = vtkImageCanvasSource2D(
    scalar_type="UnsignedChar",
    number_of_scalar_components=1,
    extent=(0, 255, 0, 255, 0, 0),
    draw_color=0,
)
canvas.FillBox(0, 255, 0, 255)
canvas.draw_color = 255
canvas.FillBox(40, 120, 40, 120)
canvas.draw_color = 255
canvas.FillBox(150, 210, 80, 180)
# Add a thin line and small dots to show morphological effects.
canvas.draw_color = 255
canvas.FillBox(60, 62, 150, 230)  # thin vertical line
canvas.FillBox(180, 183, 20, 23)  # small dot

# --- Dilation: expands bright regions ---
dilate = vtkImageDilateErode3D(kernel_size=(5, 5, 1), dilate_value=255, erode_value=0)
canvas >> dilate

# --- Erosion: shrinks bright regions ---
erode = vtkImageDilateErode3D(kernel_size=(5, 5, 1), dilate_value=0, erode_value=255)
canvas >> erode

# --- Opening (erosion then dilation): removes small bright features ---
opening = vtkImageOpenClose3D(kernel_size=(5, 5, 1), open_value=255, close_value=0)
canvas >> opening

# --- Closing (dilation then erosion): fills small dark gaps ---
closing = vtkImageOpenClose3D(kernel_size=(5, 5, 1), open_value=0, close_value=255)
canvas >> closing

# Display the dilation result.
viewer = vtkImageViewer2(input_connection=dilate.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
