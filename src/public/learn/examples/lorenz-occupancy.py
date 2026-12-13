"""Convert a uniformly sampled trajectory into a grid of visit counts."""

import argparse
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--visits", type=int, choices=range(1, 21), metavar="1..20", default=2)
parser.add_argument("--path", action="store_true", help="overlay the first 2,050 samples")
args = parser.parse_args()

trajectory = vtkXMLPolyDataReader(file_name="lorenz-samples.vtp")()
xyz = np.asarray(trajectory.points.data)
counts, edges = np.histogramdd(xyz, bins=(72, 90, 81), range=((-24, 24), (-30, 30), (0, 54)))
spacing = [axis[1] - axis[0] for axis in edges]
centers = [axis[0] + step / 2 for axis, step in zip(edges, spacing)]
grid = vtkImageData(dimensions=counts.shape, origin=centers, spacing=spacing)
grid.point_data["Visits"] = counts.ravel(order="F").astype("float32")
surface = vtkFlyingEdges3D(contour_values=[args.visits - 0.5], input_arrays={"scalars": "Visits"})(grid)
print(f"{len(xyz):,} samples · {np.count_nonzero(counts):,} occupied bins · {surface.number_of_polys:,} triangles")

view = vtkScivisView(window_title="Lorenz occupancy", background=(0.06, 0.10, 0.15),
                     gradient_background=False, orientation_axes_visibility=False)
view.show(surface, color=(0.95, 0.70, 0.38))
if args.path:
    view.show(trajectory, color=(0.31, 0.84, 0.90), lighting=False)
view.camera.focal_point = (0, 0, 24)
view.camera.position = (2, -131, 30)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
