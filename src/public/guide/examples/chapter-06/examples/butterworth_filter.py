"""Butterworth low-pass filtering in the frequency domain."""
import sys

from vtkmodules.vtkImagingFourier import (
    vtkImageButterworthLowPass,
    vtkImageFFT,
    vtkImageRFFT,
)
from vtkmodules.vtkImagingCore import vtkImageCast, vtkImageExtractComponents
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D
from vtkmodules.vtkInteractionImage import vtkImageViewer2
from vtkmodules.vtkRenderingCore import vtkRenderWindowInteractor

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a test image with sharp geometric shapes.
canvas = vtkImageCanvasSource2D(
    scalar_type="Float",
    number_of_scalar_components=1,
    extent=(0, 255, 0, 255, 0, 0),
    draw_color=0,
)
canvas.FillBox(0, 255, 0, 255)
canvas.draw_color = 255
canvas.FillBox(80, 180, 80, 180)
canvas.draw_color = 128
canvas.DrawCircle(128, 128, 80)

# Forward FFT.
fft = vtkImageFFT(dimensionality=2)
canvas >> fft

# Apply Butterworth low-pass filter in frequency domain.
# This attenuates high frequencies, producing a smooth (blurred) result.
butterworth = vtkImageButterworthLowPass(cut_off=0.1, order=2)
fft >> butterworth

# Inverse FFT to get back to spatial domain.
rfft = vtkImageRFFT(dimensionality=2)
butterworth >> rfft

# Extract real component and cast for display.
extract = vtkImageExtractComponents(components=0)
rfft >> extract

cast = vtkImageCast(output_scalar_type="UnsignedChar", clamp_overflow=True)
extract >> cast

# Display the filtered result.
viewer = vtkImageViewer2(input_connection=cast.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
