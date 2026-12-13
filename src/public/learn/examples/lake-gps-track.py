"""Build a polyline from projected GPS fixes and color it by elapsed time."""

import csv

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView

with open("LakeGininderra.csv", newline="") as source:
    fixes = list(csv.DictReader(source))
xy = np.array([(float(r["Easting(m)"]), float(r["Northing(m)"])) for r in fixes])
xy -= xy[0].copy()
minutes = np.array([float(r["Time(s)"]) / 60 for r in fixes])
points = np.column_stack((xy, np.zeros(len(xy))))
line = vtkCellArray(offsets=[0, len(points)], connectivity=np.arange(len(points)))
track = vtkPolyData(points=points, lines=line, point_data={"Minutes": minutes})

distance = np.linalg.norm(np.diff(xy, axis=0), axis=1).sum()
print(f"{len(points)} fixes in {minutes[-1]:.2f} minutes; track length {distance / 1000:.2f} km")
print(f"Start to finish: {np.linalg.norm(xy[-1]):.1f} m")

view = vtkScivisView(window_title="Lake Ginninderra GPS track", size=(800, 620),
                     background=(0.06, 0.10, 0.15), gradient_background=False,
                     orientation_axes_visibility=False)
colors = vtkColorTransferFunction()
for fraction, rgb in [(0, (0.40, 0.54, 1)), (0.5, (0.96, 0.45, 0.39)), (1, (1, 0.93, 0.39))]:
    colors.AddRGBPoint(fraction * minutes[-1], *rgb)
view.lookup_table_manager["Minutes"] = colors
view.show(track, color_array_name="Minutes", line_width=4, lighting=False)
view.camera.focal_point = track.center
cx, cy, _ = track.center
view.camera.position = (cx, cy, 4000)
view.camera.view_up = (0, 1, 0)
view.camera.parallel_projection = True
view.ResetCamera()
view.Start()
