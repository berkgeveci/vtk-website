"""Give a helical centerline a polygonal cross-section."""

import argparse

import numpy as np
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkFiltersCore import vtkTriangleFilter, vtkTubeFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--sides", type=int, choices=range(3, 25), metavar="3..24", default=3)
args = parser.parse_args()

angle = np.linspace(0, 5 * np.pi, 121)
xyz = np.column_stack((1.3 * np.cos(angle), 1.3 * np.sin(angle), angle / 5))
centerline = vtkLineSource(points=vtkPoints(data=xyz), resolution=1)
tube = vtkTubeFilter(radius=0.22, number_of_sides=args.sides, capping=True, sides_share_vertices=False)
surface = (centerline >> tube >> vtkTriangleFilter())()
print(f"{len(xyz)} centerline points · {args.sides} sides · {surface.number_of_polys:,} triangles")

view = vtkScivisView(window_title="A tube around a spring", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
view.show(surface, color=(0.27, 0.84, 0.78))
view.camera.focal_point = (0, 0, np.pi / 2)
view.camera.position = (-4, -8, 5)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
