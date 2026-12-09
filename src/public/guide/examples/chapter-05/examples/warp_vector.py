"""Warp a sphere by a vector field to visualize displacement."""
import sys

import numpy as np

from vtkmodules.vtkFiltersGeneral import vtkWarpVector
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkViewsScivis import vtkScivisView

# Create a sphere.
output = vtkSphereSource(theta_resolution=30, phi_resolution=30)()

# Vary radial displacement with azimuth. Points at the origin stay fixed.
xyz = np.asarray(output.points.data, dtype=np.float64)
radii = np.linalg.norm(xyz, axis=1, keepdims=True)
directions = np.divide(xyz, radii, out=np.zeros_like(xyz), where=radii > 0)
azimuth = np.arctan2(xyz[:, 1], xyz[:, 0])
scale = 0.2 * (1.0 + 0.5 * np.sin(5 * azimuth))
output.point_data["Displacement"] = directions * scale[:, None]

# Warp the sphere by the displacement vectors.
warp = vtkWarpVector(input_arrays={"vectors": "Displacement"}, scale_factor=1.0)
output >> warp

view = vtkScivisView(
    window_title="Radial displacement", size=(400, 400), background=(0.2, 0.3, 0.4),
    gradient_background=False, orientation_axes_visibility=False,
)
view.show(warp, color=(0.3, 0.6, 0.9))
view.ResetCamera()
if "--non-interactive" in sys.argv:
    view.Render()
else:
    view.Start()
