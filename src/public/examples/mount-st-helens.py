"""Turn a digital elevation model into a shaded terrain mesh."""

from argparse import ArgumentParser

from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkDataSetSurfaceFilter
from vtkmodules.vtkIOImage import vtkDEMReader
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter
from vtkmodules.vtkViewsScivis import vtkScivisView


def terrain(path):
    dem = vtkDEMReader(file_name=path)()
    # The reader stores minimum elevation in the origin and elevations as absolute scalars.
    x, y, _ = dem.origin
    dem.origin = (x, y, 0)
    # Lift the XY grid by 1.6 times the elevation and compute lighting normals.
    warp = vtkWarpScalar(scale_factor=1.6, use_normal=True, normal=(0, 0, 1),
                         input_arrays={"scalars": "Elevation"})
    surface = (dem >> warp >> vtkDataSetSurfaceFilter() >> vtkPolyDataNormals())()
    return surface


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dem", help="path to SainteHelens.dem")
    parser.add_argument("--output", default="mount-st-helens.vtp")
    parser.add_argument("--view", action="store_true", help="also open an interactive view")
    args = parser.parse_args()

    surface = terrain(args.dem)
    if vtkXMLPolyDataWriter(file_name=args.output, input_data=surface).Write() != 1:
        raise OSError(f"Could not write {args.output}")

    if args.view:
        view = vtkScivisView(window_title="Mount St. Helens")
        view.show(surface, color_array_name="Elevation")
        view.ViewIsometric()
        view.Start()
