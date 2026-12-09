"""Compute and display the FFT magnitude spectrum of an image."""
import sys

from vtkmodules.vtkImagingFourier import vtkImageFFT, vtkImageFourierCenter
from vtkmodules.vtkImagingCore import vtkImageExtractComponents, vtkImageCast
from vtkmodules.vtkImagingMath import vtkImageMagnitude, vtkImageLogarithmicScale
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
canvas.FillBox(80, 180, 80, 180)

# Forward FFT (output is complex: 2 components).
fft = vtkImageFFT(dimensionality=2)
canvas >> fft

# Center the zero-frequency component.
center = vtkImageFourierCenter(dimensionality=2)
fft >> center

# Compute magnitude of complex values.
mag = vtkImageMagnitude()
center >> mag

# Log scale for better visualization.
log_scale = vtkImageLogarithmicScale(constant=15)
mag >> log_scale

# Cast to unsigned char for display.
cast = vtkImageCast(output_scalar_type="UnsignedChar", clamp_overflow=True)
log_scale >> cast

# Display the spectrum.
viewer = vtkImageViewer2(input_connection=cast.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
