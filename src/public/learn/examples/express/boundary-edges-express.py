"""Remove one face from a tetrahedron and draw the exposed boundary."""

import numpy as np
from vtkmodules import express as vx
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData

points = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
faces = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])


def surface(triangles):
    polys = vtkCellArray(offsets=3 * np.arange(len(triangles) + 1), connectivity=triangles.ravel())
    return vtkPolyData(points=points, polys=polys)


def boundary(mesh):
    return mesh.feature_edges(
        boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False,
        coloring=False,
    )


closed = surface(faces)
print(f"Closed shell: {boundary(closed).number_of_lines} boundary edges")
opened = surface(faces[:-1])
rim = boundary(opened)
print(f"Open shell: {rim.number_of_lines} boundary edges")

view = vx.view(
    window_title="Open boundary", size=(800, 520),
    camera=dict(pose=dict(position=(2, 2.6, 1.8), focal_point=(0.3, 0.3, 0.3), view_up=(0, 0, 1))),
)
view.show(opened, color="steel_blue")
view.show(rim, color="tomato", line_width=5, lighting=False)
view.ResetCamera()
view.Start()
