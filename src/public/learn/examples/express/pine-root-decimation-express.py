"""Measure how much of a pine-root mesh survives an error-limited decimation."""

import argparse
from pathlib import Path

from vtkmodules import express as vx

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--error", type=float, default=0.0005, help="absolute error limit")
parser.add_argument("--original", action="store_true", help="display the input triangles")
parser.add_argument("--detail", action="store_true", help="inspect the triangles at a branch junction")
args = parser.parse_args()
if not Path("pine_root.tri").is_file():
    parser.error("run from the directory containing pine_root.tri")

root = vx.read("pine_root.tri", flip_normals=False)
simplified = root.decimate_pro(
    target_reduction=0.9, error_is_absolute=True, absolute_error=args.error,
    accumulate_error=True, feature_angle=30,
)
before, after = root.number_of_polys, simplified.number_of_polys
print(f"{before:,} to {after:,} triangles ({1 - after / before:.1%} removed)")

view = vx.view(
    window_title="Pine-root decimation", size=(800, 620),
    background=(0.06, 0.10, 0.15), gradient_background=False,
    orientation_axes_visibility=False,
    camera=dict(pose=dict(position=(40, -250, 48), focal_point=root.center, view_up=(0, 0, 1))),
)
view.show(root if args.original else simplified, color="burlywood", edge_color=(0.26, 0.14, 0.07),
          representation="surfacewithedges" if args.detail else "surface")
view.renderer.ResetCamera(root.bounds)
if args.detail:
    view.camera.focal_point = (40, 37, 65)
    view.camera.position = (40, -250, 65)
    view.camera.parallel_projection = True
    view.camera.parallel_scale = 9
view.Start()
