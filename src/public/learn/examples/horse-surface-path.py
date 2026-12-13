"""Measure a hoof-to-hoof route along the edges of a triangle mesh."""

import argparse

import numpy as np
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkFiltersModeling import vtkDijkstraGraphGeodesicPath
from vtkmodules.vtkFiltersSources import vtkLineSource, vtkSphereSource
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--vertices", nargs=2, type=int, default=(347, 604), metavar=("START", "END"))
args = parser.parse_args()

horse = vtkXMLPolyDataReader(file_name="horse.vtp")()
start, end = args.vertices
if start == end or not all(0 <= i < horse.number_of_points for i in (start, end)):
    parser.error(f"choose two distinct vertex IDs from 0 to {horse.number_of_points - 1}")
path = vtkDijkstraGraphGeodesicPath(start_vertex=start, end_vertex=end)(horse)
if path.number_of_points < 2:
    parser.error("the selected vertices have no connecting edge path")

route = np.asarray(path.points.data)
a, b = np.asarray(horse.points.data)[[start, end]]
length = np.linalg.norm(np.diff(route, axis=0), axis=1).sum()
straight = np.linalg.norm(b - a)
print(f"{len(route)} route vertices; edge path {length:.5f}; straight line {straight:.5f}")
if straight > 0:
    print(f"Edge path / straight line: {length / straight:.2f}")

view = vtkScivisView(window_title="Surface distance", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
view.show(horse, color="wheat", opacity=0.52)
view.show(path >> vtkTubeFilter(radius=0.00135, number_of_sides=12), color="tomato", lighting=False)
chord = vtkLineSource(point1=a, point2=b)
view.show(chord >> vtkTubeFilter(radius=0.00065, number_of_sides=10), color="turquoise", lighting=False)
for tip in (a, b):
    view.show(vtkSphereSource(center=tip, radius=0.003), color="white")
view.camera.focal_point = horse.center
view.camera.position = (0.46, 0.06, -0.07)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
