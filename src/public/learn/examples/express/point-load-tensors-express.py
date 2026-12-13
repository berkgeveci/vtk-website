"""See how the local stress tensor changes beneath a point load."""

import argparse

from vtkmodules import express as vx

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--slice", type=int, choices=range(8), default=3, metavar="0–7")
args = parser.parse_args()

field = vx.point_load(
    load_value=100, poissons_ratio=0.1, sample_dimensions=(8, 8, 8),
    model_bounds=(-10, 10, -10, 10, -10, 10),
)
plane = field.image_geometry(extent=(args.slice, args.slice, 0, 7, 0, 7))
sphere = vx.sphere(theta_resolution=24, phi_resolution=16)
ellipsoids = plane.tensor_glyph(
    source_data=sphere, scale_factor=32, clamp_scaling=True, max_scale_factor=2.25,
)
lo, hi = plane.point_data["ImageScalars"].range
print(f"{plane.number_of_points} tensors at x = {plane.bounds[0]:.2f}; effective stress {lo:.3f} to {hi:.3f}")

view = vx.view(
    window_title="Point-load stress", size=(800, 620),
    background=(0.06, 0.10, 0.15), gradient_background=False,
    orientation_axes_visibility=False,
    camera=dict(pose=dict(position=(50, 13, 12), focal_point=(0, 0, 0), view_up=(0, 0, 1))),
)
view.show(ellipsoids, color="turquoise", ambient=0.55, diffuse=0.45)
view.show(vx.cone(center=(0, 0, 12), height=3, radius=0.6, direction=(0, 0, -1)), color="tomato")
view.renderer.ResetCamera((-10, 10, -10, 10, -10, 14))
view.Start()
