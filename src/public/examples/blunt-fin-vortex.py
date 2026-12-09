"""Extract a vortex surface and trace streamlines around the blunt fin."""

from argparse import ArgumentParser

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkTubeFilter
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter, vtkXMLUnstructuredGridReader
from vtkmodules.vtkViewsScivis import vtkScivisView


def analyze(path):
    flow = vtkXMLUnstructuredGridReader(file_name=path)()
    thickness = 0.02  # m
    inlet_speed = 0.05  # m/s
    vortex_level = -0.5 * (inlet_speed / thickness) ** 2
    vortex = vtkContourFilter(contour_values=[vortex_level], input_arrays={"scalars": "lambda2"})(flow)

    # Seed across the upstream boundary layer at four heights.
    y, z = np.meshgrid(np.linspace(-0.6, 0.6, 13), [0.03, 0.08, 0.15, 0.25])
    xyz = thickness * np.column_stack((np.full(y.size, -3), y.ravel(), z.ravel()))
    seeds = vtkPolyData(points=xyz)
    trace = vtkStreamTracer(
        source_data=seeds, input_arrays={"vectors": "Velocity"},
        integration_direction="forward",
        initial_integration_step=0.0004,
        integration_step_unit=vtkStreamTracer.LENGTH_UNIT,
        maximum_propagation=0.15,
        maximum_number_of_steps=1500,
    )
    tubes = (flow >> trace >> vtkTubeFilter(radius=0.00011, number_of_sides=6))()
    return vortex, tubes


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mesh", help="path to blunt-fin-near-wall.vtu")
    parser.add_argument("--view", action="store_true", help="also open an interactive view")
    args = parser.parse_args()

    vortex, tubes = analyze(args.mesh)
    for path, surface in [("fin-vortex.vtp", vortex), ("fin-streamlines.vtp", tubes)]:
        if surface.number_of_cells == 0:
            raise ValueError(f"No cells to write to {path}")
        if vtkXMLPolyDataWriter(file_name=path, input_data=surface).Write() != 1:
            raise OSError(f"Could not write {path}")

    if args.view:
        view = vtkScivisView(window_title="Blunt-fin vortex")
        view.show(vortex, color="tomato", opacity=0.65)
        view.show(tubes, color="ivory")
        view.ViewIsometric()
        view.Start()
