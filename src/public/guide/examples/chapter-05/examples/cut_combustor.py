#!/usr/bin/env python
"""Cut the combustor and compare the slice with a grid plane (Figure 5-6)."""
from pathlib import Path

from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter, vtkStructuredGridOutlineFilter
from vtkmodules.vtkFiltersGeometry import vtkStructuredGridGeometryFilter
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkViewsScivis import vtkScivisView

data_dir = Path(__file__).resolve().parents[1] / "data"
reader = vtkMultiBlockPLOT3DReader(
    xyz_file_name=str(data_dir / "combxyz.bin"), q_file_name=str(data_dir / "combq.bin"),
    scalar_function_number=100, vector_function_number=202,
)
block = reader().GetBlock(0)

# region cut
plane = vtkPlane(origin=block.center, normal=(-0.287, 0, 0.9579))
cut = block >> vtkCutter(cut_function=plane, contour_values=[0.0])
grid_plane = block >> vtkStructuredGridGeometryFilter(extent=(0, 100, 0, 100, 9, 9))

view = vtkScivisView(window_title="Combustor", size=(1000, 800), background="white",
                     gradient_background=False)
view.show(cut, color_array_name="Density")
view.show(grid_plane, representation="wireframe", color="black")
view.show(block >> vtkStructuredGridOutlineFilter(), color="black")
# endregion cut

view.camera.position = (-2.95748, -26.7271, 44.5309)
view.camera.focal_point = (9.71821, 0.458166, 29.3999)
view.camera.view_up = (0.0184785, 0.479657, 0.877262)
view.camera.clipping_range = (11.1034, 59.5328)
view.Start()
