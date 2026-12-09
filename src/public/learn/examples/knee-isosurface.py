"""Extract an isosurface from knee-scan.vti and display it in its image bounds."""

# region pipeline
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader

reader = vtkXMLImageDataReader(file_name="knee-scan.vti")
contour = vtkContourFilter(contour_values=[77.5])
surface = reader >> contour
# endregion pipeline

# region inspect
mesh = surface()
if not reader.output.number_of_points:
    raise SystemExit("Run this script from the directory containing knee-scan.vti")
print(f"{mesh.number_of_polys:,} triangles")
# endregion inspect

# region display
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkViewsScivis import vtkScivisView

view = vtkScivisView(
    window_title="Knee isosurface", size=(800, 520),
    background=(0.045, 0.09, 0.13), gradient_background=False,
)
view.show(surface, color="ivory")
view.show(reader >> vtkOutlineFilter(), color="steel_blue")
view.ViewIsometric()
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
# endregion display
