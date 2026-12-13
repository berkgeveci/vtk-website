"""Compare bending and torsion on a cantilever beam."""

import argparse

import numpy as np
from vtkmodules.vtkFiltersGeneral import vtkWarpVector
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mode", choices=("mode1", "mode3"), default="mode1")
parser.add_argument("--scale", type=float, default=1.5)
args = parser.parse_args()

beam = vtkXMLPolyDataReader(file_name="beam-modes.vtp")()
warped = vtkWarpVector(input_arrays={"vectors": args.mode}, scale_factor=args.scale)(beam)
xyz = np.asarray(beam.points.data)
tip = np.isclose(xyz[:, 2], beam.bounds[5])
dy = np.asarray(warped.points.data)[tip, 1] - xyz[tip, 1]
print(f"Free-end y displacement: {dy.min():+.2f} to {dy.max():+.2f}")

view = vtkScivisView(window_title="Beam vibration", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
view.show(beam, representation="wireframe", color=(0.35, 0.46, 0.52))
view.show(warped, representation="surfacewithedges", edge_color=(0.17, 0.24, 0.28),
          color="turquoise" if args.mode == "mode1" else "wheat")
view.camera.focal_point = beam.center
view.camera.position = (16, 9, 14)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
