"""Extract three tissues from one segmented frog volume."""

import argparse
from pathlib import Path

from vtkmodules.vtkFiltersGeneral import vtkDiscreteFlyingEdges3D
from vtkmodules.vtkIOImage import vtkMetaImageReader
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--skeleton-opacity", type=float, default=0.65,
                    help="choose 0 to hide the skeleton, or 1 for opaque bone")
args = parser.parse_args()
if not all(Path(name).is_file() for name in ("frogtissue.mhd", "frogtissue.zraw")):
    parser.error("extract both frog data files into the current directory")

image = vtkMetaImageReader(file_name="frogtissue.mhd")()
view = vtkScivisView(window_title="Frog anatomy", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
tissues = {}
for name, label, color in [("skeleton", 13, "wheat"), ("heart", 6, "tomato"),
                           ("lungs", 11, "turquoise")]:
    shell = vtkDiscreteFlyingEdges3D(contour_values=[label], compute_scalars=False,
                                     input_arrays={"scalars": "MetaImage"})(image)
    tissues[name] = view.show(shell, color=color)
    print(f"{name}: {shell.number_of_polys:,} triangles")

tissues["skeleton"].opacity = args.skeleton_opacity
tissues["skeleton"].visibility = args.skeleton_opacity > 0
view.camera.focal_point = image.center
view.camera.position = (250, 230, 900)
view.camera.view_up = (1, 0, 0)
view.ResetCamera()
view.Start()
