"""Move an oblique slice through the Visible Woman knee volume."""

from argparse import ArgumentParser

from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import vtkImageProperty, vtkImageSlice
from vtkmodules.vtkRenderingImage import vtkImageResliceMapper
from vtkmodules.vtkViewsScivis import vtkScivisView


def create_view(scan):
    view = vtkScivisView(
        window_title="Knee slice widget", size=(900, 720),
        background=(0.045, 0.065, 0.09), gradient_background=False,
    )
    view.show(scan, representation="outline", color=(0.53, 0.66, 0.73))

    # region interaction
    plane = vtkPlane(origin=scan.center, normal=(1, 0, 0))
    mapper = vtkImageResliceMapper(input_data=scan, slice_plane=plane)
    image = vtkImageSlice(
        mapper=mapper, property=vtkImageProperty(color_window=145, color_level=80),
    )
    view.renderer.AddViewProp(image)

    widget = view.widgets.AddPlane(callback=mapper.SetSlicePlane)
    widget.origin = plane.origin
    widget.normal = plane.normal
    widget.draw_plane = False
    # endregion interaction

    x, y, z = scan.center
    camera = view.camera
    camera.focal_point = (x, y, z)
    camera.position = (x + 340, y - 380, z + 180)
    camera.view_up = (0, 0, 1)
    view.ResetCamera()
    return view


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("scan", help="path to knee-scan.vti")
    args = parser.parse_args()
    scan = vtkXMLImageDataReader(file_name=args.scan)()
    if not scan.number_of_points:
        parser.error(f"Could not read an image from {args.scan}")

    view = create_view(scan)
    view.Start()
