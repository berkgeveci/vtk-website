#!/usr/bin/env python3
"""Build a surface at a fixed distance from the lines spelling HELLO."""
from pathlib import Path

from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkFiltersHybrid import vtkImplicitModeller
from vtkmodules.vtkIOLegacy import vtkPolyDataReader
from vtkmodules.vtkViewsScivis import vtkScivisView

data_dir = Path(__file__).resolve().parents[1] / "data"
reader = vtkPolyDataReader(file_name=str(data_dir / "hello.vtk"))

# region model
distance = vtkImplicitModeller(
    sample_dimensions=(110, 40, 20), maximum_distance=0.25,
    model_bounds=(-1, 10, -1, 3, -1, 1),
)
shell = reader >> distance >> vtkContourFilter(contour_values=[0.25])
view = vtkScivisView(window_title="Implicit model", size=(1000, 600),
                     background="white", gradient_background=False)
view.show(reader, color="red", line_width=2)
view.show(shell, color=(0.2, 0.6, 0.6), opacity=0.5)
view.Start()
# endregion model
