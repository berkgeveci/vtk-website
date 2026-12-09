"""Edge detection using Sobel, Laplacian, and gradient magnitude filters."""
import sys

from vtkmodules.vtkImagingGeneral import (
    vtkImageGradientMagnitude,
    vtkImageLaplacian,
    vtkImageSobel2D,
)
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a test image with geometric shapes.
canvas = vtkImageCanvasSource2D(
    scalar_type="UnsignedChar",
    number_of_scalar_components=1,
    extent=(0, 255, 0, 255, 0, 0),
    draw_color=0,
)
canvas.FillBox(0, 255, 0, 255)
canvas.draw_color = 255
canvas.FillBox(40, 120, 40, 120)
canvas.draw_color = 180
canvas.FillBox(140, 220, 60, 200)
canvas.draw_color = 128
canvas.DrawCircle(128, 128, 60)

# --- Sobel edge detection ---
sobel = vtkImageSobel2D()
canvas >> sobel

# --- Gradient magnitude ---
grad_mag = vtkImageGradientMagnitude(dimensionality=2, handle_boundaries=True)
canvas >> grad_mag

# --- Laplacian ---
laplacian = vtkImageLaplacian(dimensionality=2)
canvas >> laplacian

# Display gradient magnitude result.
viewer = vtkImageViewer2(input_connection=grad_mag.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
