"""Median filtering to remove salt-and-pepper noise."""
import sys

from vtkmodules.vtkImagingGeneral import vtkImageMedian3D
from vtkmodules.vtkImagingMath import vtkImageMathematics
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D, vtkImageNoiseSource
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

# Add noise.
noise = vtkImageNoiseSource(whole_extent=(0, 255, 0, 255, 0, 0), minimum=0, maximum=50)

add = vtkImageMathematics(operation="Add")
[canvas, noise] >> add

# Apply median filter with 3x3x1 kernel.
median = vtkImageMedian3D(kernel_size=(3, 3, 1))
add >> median

# Display filtered result.
viewer = vtkImageViewer2(input_connection=median.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
