"""Extract the knee isosurface with Tack and write it with VTK."""

from argparse import ArgumentParser

import tack
import tack.dataset as td
from tack.interop.vtk import dataset_to_vtk, vtk_to_dataset
from vtkmodules.vtkCommonCore import VTK_FLOAT
from vtkmodules.vtkImagingCore import vtkImageCast
from vtkmodules.vtkIOXML import vtkXMLImageDataReader, vtkXMLUnstructuredGridWriter


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("scan", help="path to knee-scan.vti")
    parser.add_argument("--device", default="cpu", help="Tack device, for example cpu or cuda")
    parser.add_argument("--output", default="knee-contour.vtu")
    args = parser.parse_args()

    # region pipeline
    reader = vtkXMLImageDataReader(file_name=args.scan)
    as_float = vtkImageCast(output_scalar_type=VTK_FLOAT)
    scan = (reader >> as_float)()
    data = vtk_to_dataset(scan, dtype=tack.f32).to_device(tack.device(args.device))
    triangles = td.contour(data, "Intensity", 77.5)
    surface = dataset_to_vtk(triangles.to_device(tack.device("cpu")))
    # endregion pipeline
    if not surface.number_of_cells:
        raise ValueError("The scan produced an empty contour")
    if vtkXMLUnstructuredGridWriter(file_name=args.output, input_data=surface).Write() != 1:
        raise OSError(f"Could not write {args.output}")
    print(f"Wrote {surface.number_of_cells:,} triangles to {args.output}")
