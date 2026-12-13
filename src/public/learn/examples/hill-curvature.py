"""Compare elevation and Gaussian curvature on the same triangulated hills."""

import argparse

import numpy as np
from vtkmodules.vtkCommonComputationalGeometry import vtkParametricRandomHills
from vtkmodules.vtkFiltersGeneral import vtkCurvatures
from vtkmodules.vtkFiltersSources import vtkParametricFunctionSource, vtkSphereSource
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--elevation", action="store_true", help="color the same mesh by height")
args = parser.parse_args()

n = 121
hills = vtkParametricRandomHills(number_of_hills=20, random_seed=1)
mesh = vtkParametricFunctionSource(parametric_function=hills, u_resolution=n, v_resolution=n)
surface = (mesh >> vtkCurvatures(curvature_type="gaussian"))()
xyz = np.asarray(surface.points.data)
surface.point_data["Elevation"] = xyz[:, 2].copy()

# The angle-deficit estimate needs a complete ring of incident triangles.
k = np.array(surface.point_data["Gauss_Curvature"]).reshape(n, n)
k[[0, -1], :] = np.nan
k[:, [0, -1]] = np.nan
surface.point_data["Interior curvature"] = k.ravel()

view = vtkScivisView(window_title="Elevation and curvature", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
if args.elevation:
    field = "Elevation"
    stops = [(0, (0.10, 0.31, 0.35)), (2, (0.42, 0.72, 0.53)), (4.3, (1, 0.88, 0.53))]
else:
    field = "Interior curvature"
    stops = [(-0.2, (0.16, 0.47, 0.76)), (0, (0.93, 0.92, 0.84)), (0.2, (0.87, 0.32, 0.12))]
colors = vtkColorTransferFunction(nan_color=(0.40, 0.41, 0.42))
for value, rgb in stops:
    colors.AddRGBPoint(value, *rgb)
view.lookup_table_manager[field] = colors
view.show(surface, color_array_name=field)

# Mark two interior landmarks on this fixed terrain.
for name, xy, color in [("Summit", (6.67, 14.5), "black"), ("Saddle", (-2.67, 13.33), "magenta")]:
    i = np.argmin(np.linalg.norm(xyz[:, :2] - xy, axis=1))
    print(f"{name}: elevation {xyz[i, 2]:.2f}, Gaussian curvature {k.flat[i]:+.3f}")
    view.show(vtkSphereSource(center=xyz[i], radius=0.22), color=color)

view.camera.focal_point = surface.center
view.camera.position = (0, -16, 28)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
