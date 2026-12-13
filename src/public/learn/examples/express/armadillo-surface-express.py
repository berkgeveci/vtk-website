"""Reconstruct the Stanford Armadillo using only its vertex positions."""

import argparse
from pathlib import Path

import numpy as np
from vtkmodules import express as vx
from vtkmodules.vtkCommonDataModel import vtkPolyData

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--points", action="store_true", help="display the input samples")
parser.add_argument("--resolution", type=int, choices=(64, 128, 192), default=128)
args = parser.parse_args()
if not Path("Armadillo.ply").is_file():
    parser.error("run from the directory containing Armadillo.ply")

mesh = vx.read("Armadillo.ply")
cloud = vtkPolyData(points=mesh.points)
print(f"{cloud.number_of_points:,} input points, {cloud.number_of_cells} input cells")
view = vx.view(
    window_title="Armadillo reconstruction", size=(800, 620),
    background=(0.06, 0.10, 0.15), gradient_background=False,
    orientation_axes_visibility=False,
    camera=dict(pose=dict(position=(140, 58, -230), focal_point=cloud.center, view_up=(0, 1, 0))),
)
if args.points:
    samples = cloud.mask_points(on_ratio=10, generate_vertices=True)
    view.show(samples, color="wheat", point_size=1.5)
else:
    bounds = np.asarray(cloud.bounds).reshape(3, 2)
    span = np.ptp(bounds, axis=1)
    padded = bounds + 0.1 * span[:, None] * np.array([-1, 1])
    radius = 4 * span.max() / args.resolution
    oriented = cloud.pca_normals(
        sample_size=10, normal_orientation="graphtraversal", flip_normals=True,
    )
    distance = oriented.signed_distance(
        dimensions=(args.resolution,) * 3, bounds=padded.ravel(), radius=radius,
    )
    surface = distance.extract_distance_surface(radius=0.99 * radius)
    print(f"{surface.number_of_polys:,} reconstructed polygons")
    view.show(surface, color="wheat")

view.renderer.ResetCamera(cloud.bounds)
view.Start()
