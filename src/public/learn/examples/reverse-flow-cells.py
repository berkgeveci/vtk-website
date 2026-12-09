"""Measure cells with a mean upstream velocity of at least 10 mm/s."""

from vtkmodules.vtkFiltersCore import vtkPointDataToCellData, vtkThreshold
from vtkmodules.vtkFiltersParallel import vtkIntegrateAttributes
from vtkmodules.vtkIOXML import vtkXMLUnstructuredGridReader

reader = vtkXMLUnstructuredGridReader(file_name="blunt-fin-section.vtu")
upstream = vtkThreshold(
    input_arrays={"scalars": ("Streamwise velocity", "cells")},
    threshold_function=vtkThreshold.THRESHOLD_LOWER,
    lower_threshold=-0.01,
)
selected = reader >> vtkPointDataToCellData() >> upstream
cells = selected()
if not reader.output.number_of_cells:
    raise SystemExit("Run this script from the directory containing blunt-fin-section.vtu")
area_mm2 = 0.0
if cells.number_of_cells:
    integral = vtkIntegrateAttributes()(cells)
    area_mm2 = integral.cell_data["Area"][0] * 1e6
print(f"{cells.number_of_cells:,} cells cover {area_mm2:.2f} mm²")
