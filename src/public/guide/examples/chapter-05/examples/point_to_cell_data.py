#!/usr/bin/env python
"""Warp a grid by point displacement and threshold it by cell thickness."""
from pathlib import Path

from vtkmodules.vtkFiltersCore import vtkPointDataToCellData, vtkThreshold
from vtkmodules.vtkFiltersGeneral import vtkWarpVector
from vtkmodules.vtkIOLegacy import vtkUnstructuredGridReader
from vtkmodules.vtkViewsScivis import vtkScivisView

data_dir = Path(__file__).resolve().parents[1] / "data"
# region threshold
reader = vtkUnstructuredGridReader(
    file_name=str(data_dir / "blow.vtk"),
    scalars_name="thickness9", vectors_name="displacement9",
)
to_cells = vtkPointDataToCellData(pass_point_data=True)
warp = vtkWarpVector(input_arrays={"vectors": ("displacement9", "points")})
threshold = vtkThreshold(
    input_arrays={"scalars": ("thickness9", "cells")},
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN,
    lower_threshold=0.25, upper_threshold=0.75,
)
selected = reader >> to_cells >> warp >> threshold

view = vtkScivisView(window_title="Cell thickness")
view.show(selected, color_array_name="thickness9", color_array_association="cells")
# endregion threshold
view.Start()
