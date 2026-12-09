"""Find and visualize a stress concentration in a finite-element plate."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from vtkmodules.vtkCommonCore import vtkLookupTable
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkTubeFilter
from vtkmodules.vtkFiltersGeometry import vtkDataSetSurfaceFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOLegacy import vtkDataSetReader
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter
from vtkmodules.vtkViewsScivis import vtkScivisView


def analyze(path):
    plate = vtkDataSetReader(file_name=str(path), read_all_scalars=True)()
    x = np.asarray(plate.points.data)[:, 0]
    stress = np.asarray(plate.point_data["Nodal Stress-0"])

    # Use the outer 10% at each end of the plate as the reference region.
    end_width = 0.1 * np.ptp(x)
    near_ends = (x <= x.min() + end_width) | (x >= x.max() - end_width)
    reference = np.median(stress[near_ends])
    ratio = stress / reference
    plate.point_data["Stress ratio"] = ratio

    surface = vtkDataSetSurfaceFilter()(plate)
    contour = vtkContourFilter(contour_values=[2.0], input_arrays={"scalars": "Stress ratio"})
    boundary = (surface >> contour)()
    return surface, boundary, ratio.max()


def write_surface(path, surface):
    writer = vtkXMLPolyDataWriter(file_name=str(path), input_data=surface)
    if writer.Write() != 1:
        raise OSError(f"Could not write {path}")


def render_image(path, surface, boundary):
    colors = vtkLookupTable(number_of_table_values=6, table_range=(0, 3))
    colors.Build()
    for i, color in enumerate(
        [
            (0.10, 0.24, 0.39),
            (0.13, 0.43, 0.60),
            (0.24, 0.62, 0.70),
            (0.39, 0.74, 0.72),
            (0.94, 0.58, 0.27),
            (0.91, 0.30, 0.15),
        ]
    ):
        colors.SetTableValue(i, *color, 1.0)

    view = vtkScivisView(
        size=(1320, 660), background=(0.031, 0.075, 0.11), gradient_background=False,
        orientation_axes_visibility=False,
    )
    view.render_window.off_screen_rendering = True
    view.scalar_bars.auto_visibility = False
    view.show(surface, color_array_name="Stress ratio", color_map=colors, lighting=False)
    tubes = boundary >> vtkTubeFilter(radius=0.00055, number_of_sides=8)
    view.show(tubes, color=(1.0, 0.93, 0.69), lighting=False)
    view.ResetCamera()
    camera = view.camera
    camera.position = (0.255, -0.27, 0.7)
    camera.focal_point = (0.2, 0.05, 0)
    camera.view_up = (0, 1, 0)
    camera.parallel_projection = True
    camera.parallel_scale = 0.108
    view.renderer.ResetCameraClippingRange()
    writer = vtkPNGWriter(file_name=str(path), input_data=view.exporter.CaptureImage())
    writer.Write()
    view.render_window.Finalize()
    if writer.error_code:
        raise OSError(f"Could not write {path}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mesh", type=Path, help="path to notch_stress_fixed.vtk")
    parser.add_argument("--image", type=Path, help="optionally render a PNG")
    args = parser.parse_args()

    surface, boundary, peak = analyze(args.mesh)
    print(f"Peak stress ratio: {peak:.2f}× the reference")
    write_surface(Path("stress-surface.vtp"), surface)
    write_surface(Path("stress-boundary.vtp"), boundary)
    if args.image:
        render_image(args.image, surface, boundary)


if __name__ == "__main__":
    main()
