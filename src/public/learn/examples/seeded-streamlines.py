"""Trace three streamlines through a steady field rotating about the z axis."""

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkViewsScivis import vtkScivisView

field = vtkImageData(dimensions=(41, 41, 1), origin=(-2, -2, 0), spacing=(0.1, 0.1, 1))
x, y, z = np.asarray(field.points.data).T
field.point_data["Velocity"] = np.column_stack((-y, x, np.zeros_like(z)))

seeds = vtkLineSource(point1=(0.5, 0, 0), point2=(1.5, 0, 0), resolution=2)
tracer = vtkStreamTracer(
    source_connection=seeds.output_port, input_arrays={"vectors": ("Velocity", "points")},
    integration_direction="forward", maximum_propagation=3.0, compute_vorticity=False,
)
paths = field >> tracer
print(f"{paths().number_of_lines} streamlines")

view = vtkScivisView(
    window_title="Seeded streamlines", size=(800, 520),
    background=(0.045, 0.09, 0.13), gradient_background=False,
)
view.show(paths >> vtkTubeFilter(radius=0.025, number_of_sides=12), color="turquoise")
view.show(seeds, representation="points", color="tomato", point_size=10)
view.ResetCamera()
view.Start()
