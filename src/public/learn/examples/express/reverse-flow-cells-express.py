"""Measure cells with a mean upstream velocity of at least 10 mm/s."""

from vtkmodules import express as vx
from vtkmodules.vtkFiltersCore import vtkThreshold

grid = vx.read("blunt-fin-section.vtu")
if not grid.number_of_cells:
    raise SystemExit("Run this script from the directory containing blunt-fin-section.vtu")
cells = grid.point_data_to_cell_data().threshold(
    input_arrays={"scalars": ("Streamwise velocity", "cells")},
    threshold_function=vtkThreshold.THRESHOLD_LOWER, lower_threshold=-0.01,
)
area_mm2 = 0.0
if cells.number_of_cells:
    integral = cells.integrate_attributes()
    area_mm2 = integral.cell_data["Area"][0] * 1e6
print(f"{cells.number_of_cells:,} cells cover {area_mm2:.2f} mm²")
