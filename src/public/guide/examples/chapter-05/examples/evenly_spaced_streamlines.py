"""Demonstrate vtkEvenlySpacedStreamlines2D for automatic seed placement."""
import sys

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersFlowPaths import vtkEvenlySpacedStreamlines2D, vtkStreamTracer
from vtkmodules.vtkViewsScivis import vtkScivisView

# Create a 2D vector field: a simple vortex.
nx, ny = 64, 64
image = vtkImageData(dimensions=(nx, ny, 1), spacing=(1 / (nx - 1), 1 / (ny - 1), 1))
x, y = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
# VTK image point IDs advance along x first.
image.point_data["Velocity"] = np.column_stack((
    0.5 - y.ravel(), x.ravel() - 0.5, np.zeros(nx * ny),
))

# Use evenly-spaced streamlines for automatic seed placement.
streamer = vtkEvenlySpacedStreamlines2D(
    input_arrays={0: ("Velocity", "points")}, start_position=(0.5, 0.1, 0.0),
    separating_distance=0.1, initial_integration_step=0.5,
    integration_step_unit=vtkStreamTracer.LENGTH_UNIT, maximum_number_of_steps=500,
)
image >> streamer

view = vtkScivisView(
    window_title="Evenly spaced streamlines", size=(400, 400), background="white",
    gradient_background=False, orientation_axes_visibility=False,
)
view.show(streamer, color=(0.2, 0.4, 0.8))
view.ResetCamera()
if "--non-interactive" in sys.argv:
    view.Render()
else:
    view.Start()
