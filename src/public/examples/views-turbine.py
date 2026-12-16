"""Color the blades and hub of a 1.5-stage turbine through one shared pressure map."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonDataModel import vtkMultiBlockDataSet
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersGeometry import vtkDataSetSurfaceFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLMultiBlockDataReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingWebGPU  # noqa: F401

PITCH = 360 / 41  # degrees between neighboring passages; each row has 41


def around(wall, copies):
    """One passage's wall, in kPa, turned copies times around the turbine axis (z)."""
    surface = vtkDataSetSurfaceFilter()(wall)
    surface.point_data["Pressure (kPa)"] = surface.point_data["Pressure"] / 1000
    pieces = []
    for k in range(copies):
        turn = vtkTransform()
        turn.RotateZ(k * PITCH)
        pieces.append(vtkTransformFilter(transform=turn)(surface))
    return vtkPolyDataNormals(splitting=False, consistency=True)(vtkAppendPolyData()(pieces))


def render(path, output, size, copies):
    flow = vtkXMLMultiBlockDataReader(file_name=str(path))()
    blades, hubs = vtkMultiBlockDataSet(), vtkMultiBlockDataSet()
    for row in range(3):  # stator, rotor, stator
        walls = flow.GetBlock(row).GetBlock(1)
        for i in range(walls.GetNumberOfBlocks()):
            name = walls.GetMetaData(i).Get(vtkMultiBlockDataSet.NAME())
            if name.startswith("BLADE"):
                blades.SetBlock(row, around(walls.GetBlock(i), copies))
            elif name.startswith("HUB"):
                hubs.SetBlock(row, around(walls.GetBlock(i), copies))

    pressure = vtkColorTransferFunction(color_space="lab")
    for kpa, rgb in [(97, (0.06, 0.16, 0.38)), (115, (0.18, 0.47, 0.71)), (135, (0.94, 0.92, 0.86)),
                     (150, (0.89, 0.5, 0.25)), (164, (0.55, 0.1, 0.1))]:
        pressure.AddRGBPoint(kpa, *rgb)

    # region view
    view = vtkScivisView(size=size, background=(0.97, 0.97, 0.98), gradient_background=False,
                         orientation_axes_visibility=False)
    # One map for the array, whichever representation draws it: one scalar bar.
    view.lookup_table_manager["Pressure (kPa)"] = pressure
    view.show(blades, color_array_name="Pressure (kPa)", specular=0.15)
    view.show(hubs, color_array_name="Pressure (kPa)")
    # endregion view

    # For the picture: draw off screen and style the scalar bars.
    view.render_window.off_screen_rendering = True
    view.scalar_bars.title_font_size = 16
    view.scalar_bars.label_font_size = 13
    view.scalar_bars.text_color = (0.2, 0.2, 0.25)
    view.Render()  # the view makes the bar on its first render
    view.scalar_bars[0].label_format = "%.0f"

    cam = view.camera
    cam.focal_point = (0, 0, 0.09)
    cam.position = (0.9, -0.55, -0.55)
    cam.view_up = (0, 0, 1)
    view.ResetCamera()
    cam.Zoom(1.2)
    cam.window_center = (0.06, 0.0)  # leave the right edge to the scalar bar
    view.renderer.ResetCameraClippingRange()
    vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage()).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("flow", type=Path, help="the SU2 solution, flow.vtm")
    p.add_argument("--passages", type=int, default=31, help="how many of the 41 passages to draw")
    p.add_argument("--output", default="turbine-pressure.png")
    a = p.parse_args()
    render(a.flow, a.output, (1280, 1120), a.passages)
