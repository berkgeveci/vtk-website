"""Find distorted triangles and report their original element IDs."""

import numpy as np
from vtkmodules import express as vx
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData, vtkSelection
from vtkmodules.vtkFiltersVerdict import vtkMeshQuality

points = np.array([
    [0, 0, 0], [1, 0, 0], [0.5, np.sqrt(3) / 2, 0],
    [2, 0, 0], [3, 0, 0], [2.5, 0.01, 0],
])
mesh = vtkPolyData(
    points=points, polys=vtkCellArray(offsets=[0, 3, 6], connectivity=[0, 1, 2, 3, 4, 5]),
    cell_data={"ElementId": np.array([101, 108])},
)
metric = vtkMeshQuality.QualityMeasureTypes.ASPECT_RATIO
rated = vx.mesh_quality(mesh, triangle_quality_measure=int(metric))
ratios = np.asarray(rated.cell_data["Quality"])
print("Aspect ratios:", np.round(ratios, 2).tolist())

limit = 10
selection = vtkSelection(
    field_type="CELL", content_type="INDICES", selection_list=np.flatnonzero(ratios > limit),
)
selected = rated.extract_selection(selection)
print(f"Selected cells: {selected.number_of_cells}")
for i in range(selected.number_of_cells):
    original = selected.cell_data["vtkOriginalCellIds"][i]
    element = selected.cell_data["ElementId"][i]
    print(f"Output cell {i}: input cell {original}, element ID {element}")
