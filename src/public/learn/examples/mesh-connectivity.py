"""Count the triangles in each connected piece of a mesh."""

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter

points = np.array([
    [0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0],
    [2, 0, 0], [3, 0, 0], [2, 1, 0],
], dtype=float)
triangles = np.array([[0, 1, 2], [1, 3, 2], [4, 5, 6]])
mesh = vtkPolyData(
    points=points,
    polys=vtkCellArray(offsets=[0, 3, 6, 9], connectivity=triangles.ravel()),
)
regions = vtkConnectivityFilter(extraction_mode="allregions", color_regions=True)(mesh)
region_ids, counts = np.unique(regions.cell_data["RegionId"], return_counts=True)
print(f"Connected pieces: {len(region_ids)}")
print("Triangles per piece (largest first):", sorted(counts.tolist(), reverse=True))
