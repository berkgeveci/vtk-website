"""Reveal recirculation in a center section of an OpenFOAM blunt-fin case."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from vtkmodules.util import functions
from vtkmodules.vtkCommonDataModel import (
    VTK_QUAD, VTK_TRIANGLE, vtkCellArray, vtkPolyData, vtkUnstructuredGrid,
)
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkTubeFilter
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkRenderingAnnotation import vtkScalarBarActor
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView, vtkTextOverlayRepresentation


def analyze(path):
    with np.load(path) as data:
        points = data["points"]
        triangles = data["triangles"]
        velocity = data["velocity"]
    # region analysis
    cells = vtkCellArray(
        offsets=3 * np.arange(len(triangles) + 1, dtype=triangles.dtype),
        connectivity=triangles.ravel(),
    )
    flow = vtkUnstructuredGrid(
        points=points,
        cells=(VTK_TRIANGLE, cells),
        point_data={"Velocity": velocity},
    )

    # The section lies in the x–z plane. Use the curl normal to the section.
    U = flow.point_data["Velocity"]
    flow.point_data["Vorticity"] = functions.curl(U)[:, 1].copy()
    flow.point_data["Streamwise velocity"] = U[:, 0].copy()

    # Trace the zero crossing that bounds the region of reverse flow.
    zero = vtkContourFilter(contour_values=[0.0], input_arrays={"scalars": "Streamwise velocity"})
    reverse_boundary = zero(flow)

    # Seed both the incoming flow and the roll just upstream of the fin.
    seed_points = np.array(
        [[-0.034, 0, z] for z in (0.002, 0.004, 0.006, 0.009, 0.013)]
        + [[-0.012, 0, z] for z in (0.0010, 0.0029, 0.0041)]
    )
    seeds = vtkPolyData(points=seed_points)
    trace = vtkStreamTracer(
        source_data=seeds, input_arrays={"vectors": "Velocity"},
        surface_streamlines=True,
        integration_direction="both",
        maximum_propagation=0.072,
        maximum_number_of_steps=2000,
    )
    streamlines = (flow >> trace >> vtkTubeFilter(radius=0.000031, number_of_sides=6))()
    # endregion analysis
    return flow, reverse_boundary, streamlines


def solid_quad(xz):
    points = np.array([(x, 0.0002, z) for x, z in xz])
    return vtkUnstructuredGrid(
        points=points,
        cells=(VTK_QUAD, vtkCellArray(offsets=[0, 4], connectivity=[0, 1, 2, 3])),
    )


def render(path, flow, boundary, streamlines):
    colors = vtkColorTransferFunction()
    for value, color in [
        (-30, (0.19, 0.67, 0.87)),
        (-12, (0.12, 0.40, 0.63)),
        (0, (0.10, 0.20, 0.30)),
        (10, (0.62, 0.31, 0.22)),
        (30, (0.97, 0.58, 0.31)),
    ]:
        colors.AddRGBPoint(value, *color)

    view = vtkScivisView(
        size=(1440, 600), background=(0.032, 0.071, 0.11), gradient_background=False,
        orientation_axes_visibility=False,
    )
    view.render_window.off_screen_rendering = True
    view.render_window.multi_samples = 4
    view.scalar_bars.auto_visibility = False
    view.show(flow, color_array_name="Vorticity", color_map=colors, lighting=False)

    plate = solid_quad([(-0.059, -0.0008), (0.009, -0.0008), (0.009, 0), (-0.059, 0)])
    fin = solid_quad([(0, 0), (0.009, 0), (0.009, 0.018), (0, 0.018)])
    view.show(plate, color=(0.34, 0.43, 0.51), lighting=False)
    view.show(fin, color=(0.20, 0.28, 0.36), lighting=False)
    view.show(streamlines, color=(0.82, 0.94, 0.98), position=(0, -0.00010, 0), lighting=False)
    view.show(boundary, color=(1, 0.79, 0.34), position=(0, -0.00020, 0),
              line_width=2, lighting=False)

    for title, position, color in [
        ("Incoming flow  ->", (82, 516), (0.82, 0.89, 0.95)),
        ("Fin", (1297, 324), (0.82, 0.89, 0.95)),
        ("Plate", (1166, 108), (0.82, 0.89, 0.95)),
        ("Reverse-flow boundary", (82, 39), (1, 0.79, 0.34)),
    ]:
        view += vtkTextOverlayRepresentation(text=title, position=position, color=color, font_size=20)

    # Place a horizontal legend below the section so it clears the fin annotation.
    scale = vtkScalarBarActor(
        lookup_table=colors, title="Vorticity normal to section (1/s)",
        orientation="horizontal", number_of_labels=5, label_format="%.0f",
        width=0.31, height=0.108, position=(0.59, 0.046),
    )
    for text in (scale.title_text_property, scale.label_text_property):
        text.color = (0.82, 0.89, 0.95)
        text.bold = text.italic = text.shadow = False

    view.renderer.AddViewProp(scale)

    view.ResetCamera()
    camera = view.camera
    camera.focal_point = (-0.025, 0, 0.007)
    camera.position = (-0.025, -0.1, 0.007)
    camera.view_up = (0, 0, 1)
    camera.parallel_projection = True
    camera.parallel_scale = 0.014
    view.renderer.ResetCameraClippingRange()
    writer = vtkPNGWriter(file_name=str(path), input_data=view.exporter.CaptureImage())
    writer.Write()
    view.render_window.Finalize()
    if writer.error_code:
        raise OSError(f"Could not write {path}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("section", type=Path, help="path to blunt-fin-section.npz")
    parser.add_argument("--image", type=Path, default=Path("blunt-fin-flow.png"))
    args = parser.parse_args()
    render(args.image, *analyze(args.section))


if __name__ == "__main__":
    main()
