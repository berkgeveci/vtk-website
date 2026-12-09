"""Image convolution with a custom sharpening kernel."""
import sys

from vtkmodules.vtkImagingGeneral import vtkImageConvolve
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a test image with geometric shapes.
canvas = vtkImageCanvasSource2D(
    scalar_type="Float",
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

# Apply a 3x3 sharpening kernel.
kernel = [
     0, -1,  0,
    -1,  5, -1,
     0, -1,  0,
]
convolve = vtkImageConvolve(kernel3x3=kernel)
canvas >> convolve

# Display convolved result.
viewer = vtkImageViewer2(input_connection=convolve.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
