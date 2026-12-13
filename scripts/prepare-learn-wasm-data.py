"""Prepare the browser inputs from the VTK Examples plate.vtk and the point-load model."""

import argparse
from pathlib import Path

from vtkmodules.vtkImagingHybrid import vtkPointLoad
from vtkmodules.vtkIOLegacy import vtkPolyDataReader
from vtkmodules.vtkIOXML import vtkXMLImageDataWriter, vtkXMLPolyDataWriter

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("plate", type=Path, help="path to the VTK Examples plate.vtk file")
args = parser.parse_args()
if not args.plate.is_file():
    parser.error("plate.vtk was not found")
out = Path(__file__).resolve().parents[1] / "src/public/learn/data"
plate = vtkPolyDataReader(file_name=str(args.plate), read_all_vectors=True)()
if not {"mode1", "mode3"}.issubset(plate.point_data.keys()):
    parser.error("the input must contain mode1 and mode3")
field = vtkPointLoad(load_value=100, poissons_ratio=0.1, sample_dimensions=(8, 8, 8),
                     model_bounds=(-10, 10, -10, 10, -10, 10))()
for mesh, writer, name in [(plate, vtkXMLPolyDataWriter, "beam-modes.vtp"),
                           (field, vtkXMLImageDataWriter, "point-load.vti")]:
    if not writer(input_data=mesh, file_name=str(out / name)).Write():
        raise SystemExit(f"could not write {name}")
