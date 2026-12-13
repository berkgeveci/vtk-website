"""See how the local stress tensor changes beneath a point load."""

import argparse

from vtkmodules.vtkFiltersCore import vtkTensorGlyph
from vtkmodules.vtkFiltersGeometry import vtkImageDataGeometryFilter
from vtkmodules.vtkFiltersSources import vtkConeSource, vtkSphereSource
from vtkmodules.vtkImagingHybrid import vtkPointLoad
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--slice", type=int, choices=range(8), default=3, metavar="0–7")
args = parser.parse_args()

field = vtkPointLoad(load_value=100, poissons_ratio=0.1, sample_dimensions=(8, 8, 8),
                     model_bounds=(-10, 10, -10, 10, -10, 10))
section = vtkImageDataGeometryFilter(extent=(args.slice, args.slice, 0, 7, 0, 7))
plane = (field >> section)()
sphere = vtkSphereSource(theta_resolution=24, phi_resolution=16)
ellipsoids = vtkTensorGlyph(source_connection=sphere.output_port, scale_factor=32,
                            clamp_scaling=True, max_scale_factor=2.25)(plane)
lo, hi = plane.point_data["ImageScalars"].range
print(f"{plane.number_of_points} tensors at x = {plane.bounds[0]:.2f}; effective stress {lo:.3f} to {hi:.3f}")

view = vtkScivisView(window_title="Point-load stress", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
view.show(ellipsoids, color="turquoise", ambient=0.55, diffuse=0.45)
view.show(vtkConeSource(center=(0, 0, 12), height=3, radius=0.6, direction=(0, 0, -1)), color="tomato")
view.camera.focal_point = (0, 0, 0)
view.camera.position = (50, 13, 12)
view.camera.view_up = (0, 0, 1)
view.renderer.ResetCamera((-10, 10, -10, 10, -10, 14))
view.Start()
