"""Render two mantle fields as overlapping volumes in one view."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkFiltersCore import vtkResampleToImage
from vtkmodules.vtkFiltersSources import vtkRegularPolygonSource
from vtkmodules.vtkImagingCore import vtkExtractVOI
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIONetCDF import vtkNetCDFCFReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingWebGPU  # noqa: F401
import vtkmodules.vtkRenderingVolumeWebGPU  # noqa: F401

HOT = "temperature anomaly"
SPIN = "spin transition-induced density anomaly"


def transfer(stops):
    """A color and an opacity function from (value, rgb, opacity) stops."""
    colors, opacity = vtkColorTransferFunction(), vtkPiecewiseFunction()
    for value, rgb, alpha in stops:
        colors.AddRGBPoint(value, *rgb)
        opacity.AddPoint(value, alpha)
    return colors, opacity


def render(path, output, size, samples):
    reader = vtkNetCDFCFReader(file_name=str(path), spherical_coordinates=True)
    reader.UpdateInformation()
    for name in (HOT, SPIN):
        reader.SetVariableArrayStatus(name, True)
    shell = reader()  # a spherical shell, in km
    # Volumes are ray-cast through an image: sample the shell onto a cube of points.
    cube = vtkResampleToImage(sampling_dimensions=(samples,) * 3, use_input_bounds=True)(shell)
    # Keep the half of the planet facing away, so the camera looks into the cut.
    n = samples - 1
    half = vtkExtractVOI(voi=(0, n, n // 2, n, 0, n))(cube)

    hot_colors, hot_opacity = transfer([(80, (0.6, 0.1, 0.05), 0.0), (200, (0.9, 0.35, 0.1), 0.35),
                                        (400, (1.0, 0.7, 0.3), 0.8), (650, (1.0, 0.95, 0.7), 1.0)])
    spin_colors, spin_opacity = transfer([(-80, (0.6, 0.8, 1.0), 1.0), (-30, (0.3, 0.5, 1.0), 0.6),
                                          (-8, (0.15, 0.25, 0.7), 0.0), (0, (0, 0, 0), 0.0)])

    # region view
    view = vtkScivisView(size=size, background=(0.02, 0.03, 0.06), gradient_background=False,
                         orientation_axes_visibility=False)
    for name, colors, opacity in [(HOT, hot_colors, hot_opacity), (SPIN, spin_colors, spin_opacity)]:
        volume = view.show(half, "volume", color_transfer_function=colors, scalar_opacity=opacity,
                           interpolation_type="linear", scalar_opacity_unit_distance=40)
        volume.ColorByPointArray(name)
    # The core where the cut crosses it.
    core = vtkRegularPolygonSource(radius=3485, normal=(0, -1, 0), number_of_sides=180)
    view.show(core, color=(0.62, 0.36, 0.2), specular=0.2)
    # endregion view

    # For the picture: draw off screen, with no scalar bars.
    view.render_window.off_screen_rendering = True
    view.scalar_bars.auto_visibility = False

    cam = view.camera
    cam.focal_point = (0, 0, 0)
    cam.position = (0, -26000, 0)
    cam.view_up = (0, 0, 1)
    cam.Azimuth(-35)
    cam.Elevation(25)
    view.ResetCamera()
    cam.Zoom(1.25)
    view.renderer.ResetCameraClippingRange()
    vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage()).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("nc", type=Path, help="a SciVis 2021 contest step, spherical010.nc")
    p.add_argument("--samples", type=int, default=320, help="points along each side of the cube")
    p.add_argument("--output", default="mantle-volumes.png")
    a = p.parse_args()
    render(a.nc, a.output, (1280, 1120), a.samples)
