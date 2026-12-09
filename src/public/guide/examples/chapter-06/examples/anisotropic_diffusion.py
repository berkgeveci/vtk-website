"""Anisotropic diffusion for edge-preserving smoothing."""
import sys

from vtkmodules.vtkImagingGeneral import vtkImageAnisotropicDiffusion2D
from vtkmodules.vtkImagingMath import vtkImageMathematics
from vtkmodules.vtkImagingSources import vtkImageCanvasSource2D, vtkImageNoiseSource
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

# Add noise.
noise = vtkImageNoiseSource(whole_extent=(0, 255, 0, 255, 0, 0), minimum=0, maximum=40)

add = vtkImageMathematics(operation="Add")
[canvas, noise] >> add

# Anisotropic diffusion: smooths noise while preserving edges.
diffusion = vtkImageAnisotropicDiffusion2D(
    number_of_iterations=10, diffusion_threshold=20.0, diffusion_factor=1.0,
)
add >> diffusion

# Display diffused result.
viewer = vtkImageViewer2(input_connection=diffusion.output_port, size=(400, 400))
viewer.renderer.background = (0.2, 0.3, 0.4)

interactor = vtkRenderWindowInteractor()
viewer.SetupInteractor(interactor)
viewer.Render()

if "--non-interactive" not in sys.argv:
    interactor.Start()
