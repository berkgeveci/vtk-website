"""Select the cells under a screen rectangle on a car body and measure their area."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np

from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersExtraction import vtkExtractSelection
from vtkmodules.vtkFiltersVerdict import vtkCellSizeFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import (
    vtkScivisView, vtkSurfaceRepresentation, vtkTextOverlayRepresentation)
import vtkmodules.vtkRenderingWebGPU  # noqa: F401


def render(path, output, size, half):
    # Shade the body by outward normals, sharp at its edges.
    normals = vtkPolyDataNormals(feature_angle=40, auto_orient_normals=True)
    body = normals(vtkXMLPolyDataReader(file_name=str(path))())
    body.cell_data["Cp"] = body.cell_data["static(p)_coeffMean"]

    colors = vtkColorTransferFunction(color_space="diverging")
    for value, rgb in [(-1.0, (0.23, 0.30, 0.75)), (0.0, (0.87, 0.87, 0.87)), (1.0, (0.71, 0.02, 0.15))]:
        colors.AddRGBPoint(value, *rgb)

    # region view
    view = vtkScivisView(size=size, background=(0.97, 0.97, 0.98), gradient_background=False,
                         orientation_axes_visibility=False, use_light_kit=True,
                         selector={"mode": "surface"})
    view.lookup_table_manager["Cp"] = colors
    car = view.show(body, color_array_name="Cp", specular=0.2)
    # The view draws a selection over the surface it was made on.
    car.selection_representation = vtkSurfaceRepresentation.SURFACE
    highlight = car.GetSelectionActor().property
    highlight.color, highlight.opacity = (1.0, 0.78, 0.1), 0.6
    # endregion view

    # For the picture: draw off screen and style the scalar bars.
    view.render_window.off_screen_rendering = True
    view.scalar_bars.label_font_size = 13
    view.scalar_bars.title_font_size = 16
    view.scalar_bars.text_color = (0.2, 0.2, 0.25)

    cam = view.camera
    cam.focal_point = (-0.5, 0, 0.17)
    cam.position = (1.6, -1.25, 0.95)
    cam.view_up = (0, 0, 1)
    view.ResetCamera()
    cam.Zoom(1.05)
    cam.window_center = (0.12, 0.0)  # leave the right edge to the scalar bar
    view.Render()
    view.scalar_bars[0].title = "Mean Cp"
    view.scalar_bars[0].label_format = "%.1f"

    # The cells drawn under a square of the window, in pixels from the lower left,
    # centered where the middle of the rear slant lands on the screen.
    renderer = view.renderer
    renderer.SetWorldPoint(-0.048, 0.0, 0.215, 1.0)
    renderer.WorldToDisplay()
    x, y, _ = renderer.GetDisplayPoint()
    # region select
    view.selector.SelectCells()
    view.selector.SelectRegion(int(x - half), int(y - half), int(x + half), int(y + half))
    extract = vtkExtractSelection()
    extract.SetInputData(0, body)
    extract.SetInputData(1, view.selector.current_selection)
    extract.Update()
    picked = extract.GetOutput()
    sizes = vtkCellSizeFilter(compute_area=True, compute_length=False, compute_volume=False,
                              compute_vertex_count=False)(picked)
    area = np.sum(sizes.cell_data["Area"])
    cp = np.asarray(picked.cell_data["Cp"])
    view += vtkTextOverlayRepresentation(
        text=f"{picked.number_of_cells:,} cells selected\n{area * 1e4:.0f} cm², mean Cp {cp.mean():.2f}",
        position=(28, 28), font_size=22, color=(0.15, 0.15, 0.2))
    # endregion select
    print(f"{picked.number_of_cells} cells, {area * 1e4:.0f} cm², mean Cp {cp.mean():.2f}")
    vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage()).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("boundary", type=Path, help="AhmedML boundary_N.vtp")
    p.add_argument("--half", type=int, default=110, help="half the side of the square, in pixels")
    p.add_argument("--output", default="ahmed-selection.png")
    a = p.parse_args()
    render(a.boundary, a.output, (1280, 1120), a.half)
