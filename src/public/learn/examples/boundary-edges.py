"""Remove one face from a tetrahedron and draw the exposed boundary."""

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkFiltersCore import vtkFeatureEdges
from vtkmodules.vtkViewsScivis import vtkScivisView

points = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
faces = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])


def surface(triangles):
    polys = vtkCellArray(offsets=3 * np.arange(len(triangles) + 1), connectivity=triangles.ravel())
    return vtkPolyData(points=points, polys=polys)


boundary = vtkFeatureEdges(
    boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False,
    coloring=False,
)
closed = surface(faces)
print(f"Closed shell: {boundary(closed).number_of_lines} boundary edges")
opened = surface(faces[:-1])
rim = boundary(opened)
print(f"Open shell: {rim.number_of_lines} boundary edges")

view = vtkScivisView(window_title="Open boundary", size=(800, 520))
view.show(opened, color="steel_blue")
view.show(rim, color="tomato", line_width=5, lighting=False)
view.camera.position = (2, 2.6, 1.8)
view.camera.focal_point = (0.3, 0.3, 0.3)
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
