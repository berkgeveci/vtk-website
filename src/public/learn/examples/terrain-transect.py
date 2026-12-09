"""Sample elevation along an oblique line through the Mount St. Helens crater."""

import numpy as np
from vtkmodules.vtkFiltersCore import vtkProbeFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkIOXML import vtkXMLImageDataReader

terrain = vtkXMLImageDataReader(file_name="st-helens-crater.vti")()
if not terrain.number_of_points:
    raise SystemExit("Run this script from the directory containing st-helens-crater.vti")
west, east, south, north, z, _ = terrain.bounds
height = north - south
start = (west, south + 0.25 * height, z)
end = (east, south + 0.75 * height, z)
line = vtkLineSource(point1=start, point2=end, resolution=120)

samples = (line >> vtkProbeFilter(source_data=terrain))()
valid = np.asarray(samples.point_data["vtkValidPointMask"], dtype=bool)
elevation = np.where(valid, samples.point_data["Elevation"], np.nan)
length = np.linalg.norm(np.subtract(end, start))
distance = np.linspace(0, length, samples.number_of_points)

np.savetxt(
    "terrain-transect.csv", np.column_stack((distance, elevation)),
    delimiter=",", header="distance_m,elevation_m", comments="", fmt="%.1f",
)
print(f"{valid.sum()} of {len(valid)} samples inside the terrain")
