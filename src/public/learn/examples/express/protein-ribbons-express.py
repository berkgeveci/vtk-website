"""Look at one PDB structure as atom positions or as a ribbon."""

import argparse
from pathlib import Path

from vtkmodules import express as vx

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--atoms", action="store_true", help="show atom positions")
args = parser.parse_args()
if not Path("2j6g.pdb").is_file():
    parser.error("run from the directory containing 2j6g.pdb")

atoms, molecule = vx.read("2j6g.pdb")
ribbon = atoms.protein_ribbon()
print(f"{atoms.number_of_points:,} atom positions; {ribbon.number_of_cells:,} ribbon cells")

view = vx.view(
    window_title="Protein structure", size=(800, 620),
    background=(0.06, 0.10, 0.15), gradient_background=False,
    orientation_axes_visibility=False,
    camera=dict(pose=dict(position=(100, 90, 30), focal_point=atoms.center, view_up=(0, 0, 1))),
)
if args.atoms:
    view.show(atoms, representation="points", point_size=4,
              color_array_name="rgb_colors", color_mode="directscalars")
else:
    view.show(ribbon, color_array_name="RGB", color_mode="directscalars")
view.scalar_bars.auto_visibility = False
view.renderer.ResetCamera(atoms.bounds)
view.Start()
