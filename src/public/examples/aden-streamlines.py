"""Trace surface currents in the Gulf of Aden and color them by speed."""

from argparse import ArgumentParser

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersCore import vtkThreshold
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter, vtkXMLStructuredGridReader
from vtkmodules.vtkViewsScivis import vtkScivisView


def trace_currents(path):
    grid = vtkXMLStructuredGridReader(file_name=path)()
    xmin, xmax, ymin, ymax, _, _ = grid.extent
    nx, ny = xmax - xmin + 1, ymax - ymin + 1

    # Use a local planar approximation to the longitude/latitude grid.
    xyz = np.asarray(grid.points.data).copy()
    xyz[:, :2] -= xyz[0, :2]
    xyz[:, 0] *= np.cos(np.deg2rad(13))
    xyz[:, 2] = 0
    grid.points = xyz
    velocity = np.asarray(grid.point_data["vec"]).copy()
    velocity[:, 2] = 0
    wet = np.asarray(grid.point_data["TEMP"]) > 0
    grid.point_data["Velocity"] = velocity
    grid.point_data["Speed"] = np.linalg.norm(velocity, axis=-1)
    grid.point_data["Water"] = wet.astype(np.uint8)

    # Keep only cells whose vertices are all in water.
    water = vtkThreshold(
        upper_threshold=1, threshold_function=vtkThreshold.THRESHOLD_UPPER, all_scalars=True,
        input_arrays={"scalars": ("Water", "points")},
    )
    surface = (grid >> water >> vtkGeometryFilter())()

    seed_grid = xyz.reshape(ny, nx, 3)[2:-2:3, 2:-2:3]
    seed_mask = wet.reshape(ny, nx)[2:-2:3, 2:-2:3]
    seeds = vtkPolyData(points=seed_grid[seed_mask])
    streamlines = vtkStreamTracer(
        source_data=seeds, input_arrays={"vectors": "Velocity"},
        surface_streamlines=True,
        integration_direction="both",
        maximum_propagation=0.52,
        terminal_speed=0.018,
    )(surface)
    return surface, streamlines


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("grid", help="path to aden-surface.vts")
    parser.add_argument("--view", action="store_true", help="also open an interactive view")
    args = parser.parse_args()

    surface, streamlines = trace_currents(args.grid)
    for path, data in [("aden-water.vtp", surface), ("aden-streamlines.vtp", streamlines)]:
        if data.number_of_cells == 0:
            raise ValueError(f"No cells to write to {path}")
        if vtkXMLPolyDataWriter(file_name=path, input_data=data).Write() != 1:
            raise OSError(f"Could not write {path}")

    if args.view:
        view = vtkScivisView(window_title="Gulf of Aden currents")
        view.show(surface, color=(0.18, 0.24, 0.30), lighting=False)
        view.show(streamlines, color_array_name="Speed", line_width=2, position=(0, 0, 0.001))
        view.ViewNegativeZ()
        view.Start()
