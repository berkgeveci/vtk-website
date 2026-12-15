"""Move a line of streamline seeds through the kitchen velocity field."""

import argparse
from pathlib import Path

from vtkmodules import express as vx

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--height", type=float, default=0.71, help="height of the seed line")
args = parser.parse_args()
if not Path("kitchen.vtk").is_file():
    parser.error("run from the directory containing kitchen.vtk")

grid = vx.read("kitchen.vtk")
seeds = vx.line(point1=(0.08, 2.5, args.height), point2=(0.08, 4.5, args.height), resolution=19)
paths = grid.streamlines(
    source_data=seeds, input_arrays={"vectors": "velocity"}, integrator_type="rungekutta45",
    maximum_propagation=18, compute_vorticity=False,
)
print(f"{paths.number_of_lines} streamlines from {seeds.number_of_points} seeds")
print(f"Streamline z range: {paths.bounds[4]:.2f} to {paths.bounds[5]:.2f}")

view = vx.view(
    window_title="Kitchen airflow", size=(800, 620),
    background=(0.06, 0.10, 0.15), gradient_background=False,
    orientation_axes_visibility=False,
    camera=dict(pose=dict(position=(16, 16, 10), focal_point=grid.center, view_up=(0, 0, 1))),
)
view.show(grid, representation="outline", color="slate_grey")
# Each extent selects one grid face. The last two are the cooktop and the hood.
fixtures = [
    ((27, 27, 14, 18, 0, 11), "burlywood", 0.8),
    ((0, 0, 9, 18, 6, 12), "steel_blue", 0.3),
    ((5, 12, 23, 23, 6, 12), "steel_blue", 0.3),
    ((17, 19, 0, 11, 6, 6), "wheat", 1.0),
    ((17, 19, 0, 11, 11, 11), (0.72, 0.75, 0.80), 1.0),
]
for extent, color, opacity in fixtures:
    view.show(grid.structured_grid_geometry(extent=extent), color=color, opacity=opacity)

view.show(seeds, color="tomato", line_width=4)
view.show(paths.tube(radius=0.018, number_of_sides=8), color="turquoise", lighting=False)
view.ResetCamera()
view.Start()
