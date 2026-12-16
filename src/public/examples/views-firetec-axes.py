"""Measure a wildfire plume over a hill with grid axes, at true scale."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkFiltersGeometry import vtkStructuredGridGeometryFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLStructuredGridReader
from vtkmodules.vtkFiltersExtraction import vtkExtractGrid
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkRenderingGridAxes import vtkGridAxesHelper
from vtkmodules.vtkViewsScivis import vtkGridAxesRepresentation, vtkScivisView
import vtkmodules.vtkRenderingWebGPU  # noqa: F401


def render(path, output, size, plume):
    grid = vtkXMLStructuredGridReader(file_name=str(path))()
    # The terrain-following grid's lowest layer is the ground.
    ground = vtkStructuredGridGeometryFilter(extent=(0, 599, 0, 499, 0, 0))(grid)
    # Every other point up to 600 m is enough to find the plume's surface.
    air = vtkExtractGrid(voi=(0, 599, 0, 499, 0, 45), sample_rate=(2, 2, 2))(grid)
    hot = vtkContourFilter(contour_values=[plume], input_arrays={"scalars": "theta"})(air)

    fuel = vtkColorTransferFunction()
    for value, rgb in [(0.0, (0.13, 0.11, 0.10)), (0.25, (0.55, 0.47, 0.30)), (0.6, (0.55, 0.72, 0.38))]:
        fuel.AddRGBPoint(value, *rgb)

    # region view
    view = vtkScivisView(size=size, background=(0.97, 0.97, 0.98), gradient_background=False,
                         orientation_axes_visibility=False)
    view.render_window.off_screen_rendering = True
    view.lookup_table_manager["rhof_1"] = fuel
    view.show(ground, color_array_name="rhof_1", specular=0.0)
    view.show(hot, color=(0.93, 0.42, 0.16), specular=0.3, opacity=0.85)
    view.scalar_bars.label_font_size = 13
    view.scalar_bars.bar_height = 0.4
    view.scalar_bars.title_font_size = 15
    view.scalar_bars.text_color = (0.2, 0.2, 0.25)
    view.Render()
    view.scalar_bars[0].title = "Fuel (kg/m³)"

    axes = vtkGridAxesRepresentation(
        x_title="x (m)", y_title="y (m)", z_title="z (m)", label_font_size=15, title_font_size=17,
        label_color=(0.3, 0.3, 0.35), title_color=(0.15, 0.15, 0.2), padding=0.0)
    helper = vtkGridAxesHelper
    axes.grid_axes_actor.face_mask = helper.MAX_YZ | helper.MAX_ZX  # the two walls behind the hill
    axes.grid_axes_actor.label_unique_edges_only = True
    axes.grid_axes_actor.property.color = (0.6, 0.6, 0.65)
    view += axes
    # endregion view

    cam = view.camera
    cam.focal_point = (60, 40, 200)
    cam.position = (-1900, -2300, 1500)
    cam.view_up = (0, 0, 1)
    view.ResetCamera()
    cam.Zoom(0.96)
    cam.window_center = (0.1, 0.1)  # leave the right edge to the scalar bar
    view.renderer.ResetCameraClippingRange()
    vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage()).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("vts", type=Path, help="a FIRETEC output step, mountain_headcurve80.output.30000.vts")
    p.add_argument("--plume", type=float, default=310.0, help="the potential temperature contoured, K")
    p.add_argument("--output", default="firetec-axes.png")
    a = p.parse_args()
    render(a.vts, a.output, (1280, 1120), a.plume)
