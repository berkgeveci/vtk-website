#!/usr/bin/env python
"""Display a streamtube and the furniture in the office (Figure 5-4)."""
from pathlib import Path

from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter, vtkTubeFilter
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersGeometry import vtkStructuredGridGeometryFilter
from vtkmodules.vtkIOLegacy import vtkStructuredGridReader
from vtkmodules.vtkViewsScivis import vtkScivisView

data_dir = Path(__file__).resolve().parents[1] / "data"
reader = vtkStructuredGridReader(file_name=str(data_dir / "office.binary.vtk"))

# region streamtube
streamer = vtkStreamTracer(
    start_position=(0.1, 2.1, 0.5), maximum_propagation=500,
    initial_integration_step=0.05, integration_step_unit=vtkStreamTracer.CELL_LENGTH_UNIT,
    integration_direction="both", integrator_type="rungekutta4",
)
tube = vtkTubeFilter(input_arrays={"vectors": ("vectors", "points")},
                    radius=0.02, number_of_sides=12, vary_radius="varyradiusbyvector")
view = vtkScivisView(window_title="Office airflow", size=(1200, 800),
                     background=(0.4, 0.4, 0.5), gradient_background=False)
view.show(reader >> streamer >> tube, color_array_name="scalars", backface_culling=True)
# endregion streamtube

furniture_color = (0.59, 0.427, 0.392)
shelf_color = (0.8, 0.8, 0.6)

furniture = [
    ((11, 15, 7, 9, 8, 8), furniture_color),
    ((11, 15, 10, 12, 8, 8), furniture_color),
    ((15, 15, 7, 9, 0, 8), shelf_color),
    ((15, 15, 10, 12, 0, 8), shelf_color),
    ((13, 13, 0, 4, 0, 11), shelf_color),
    ((20, 20, 0, 4, 0, 11), shelf_color),
    ((13, 20, 0, 0, 0, 11), shelf_color),
    ((13, 20, 4, 4, 0, 11), shelf_color),
    ((13, 20, 0, 4, 0, 0), shelf_color),
    ((13, 20, 0, 4, 11, 11), shelf_color),
    ((13, 13, 15, 19, 0, 11), shelf_color),
    ((20, 20, 15, 19, 0, 11), shelf_color),
    ((13, 20, 15, 15, 0, 11), shelf_color),
    ((13, 20, 19, 19, 0, 11), shelf_color),
    ((13, 20, 15, 19, 0, 0), shelf_color),
    ((13, 20, 15, 19, 11, 11), shelf_color),
    ((20, 20, 6, 13, 10, 13), (0.3, 0.3, 0.5)),
    ((0, 0, 9, 10, 14, 16), (0, 0, 0)),
    ((0, 0, 9, 10, 0, 6), (0, 0, 0)),
]
for extent, color in furniture:
    panel = reader >> vtkStructuredGridGeometryFilter(extent=extent)
    view.show(panel, color=color)
view.show(reader >> vtkStructuredGridOutlineFilter(), color="black")

camera = view.camera
camera.position = (-4.76183, -10.4426, 3.17203)
camera.focal_point = (2.43584, 2.15046, 1.11104)
camera.view_up = (0.0511273, 0.132773, 0.989827)
camera.clipping_range = (0.726079, 36.3039)
camera.view_angle = 18.604
camera.Zoom(1.2)
view.Start()
