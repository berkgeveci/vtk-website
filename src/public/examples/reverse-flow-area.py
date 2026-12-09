"""Run with the downloaded blunt-fin-section.vtu in the working directory."""

from vtkmodules.vtkFiltersGeneral import vtkClipDataSet
from vtkmodules.vtkFiltersParallel import vtkIntegrateAttributes
from vtkmodules.vtkIOXML import vtkXMLUnstructuredGridReader

section = vtkXMLUnstructuredGridReader(file_name="blunt-fin-section.vtu")()

clip = vtkClipDataSet(inside_out=True, input_arrays={"scalars": "Streamwise velocity"})
measure = section >> clip >> vtkIntegrateAttributes()

for upstream_speed in (0, 5, 10, 15):  # mm/s
    clip.value = -upstream_speed / 1000  # mesh velocities are in m/s
    result = measure()
    area = result.cell_data["Area"][0] * 1e6  # m² to mm²
    print(f"{upstream_speed:2d} mm/s: {area:.1f} mm²")
