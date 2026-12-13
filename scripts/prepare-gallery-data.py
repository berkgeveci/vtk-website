"""Prepare the Learn CT, cars, Fourier and Lorenz inputs from VTK Examples data."""

import argparse
import csv
import gzip
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np
from scipy.integrate import solve_ivp
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkImagingColor import vtkImageLuminance
from vtkmodules.vtkIOImage import vtkJPEGReader, vtkMetaImageReader, vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLImageDataWriter, vtkXMLPolyDataWriter

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("data", type=Path, help="VTK Examples src/Testing/Data directory")
args = parser.parse_args()
out = Path(__file__).resolve().parents[1] / "src/public/learn/data"


def write_xml(data, writer, name):
    if not writer(file_name=str(out / name), input_data=data, encode_appended_data=False).Write():
        raise RuntimeError(f"Could not write {name}")


with tempfile.TemporaryDirectory() as directory:
    header = Path(directory) / "FullHead.mhd"
    shutil.copyfile(args.data / header.name, header)
    with gzip.open(args.data / "FullHead.raw.gz", "rb") as source, header.with_suffix(".raw").open("wb") as raw:
        shutil.copyfileobj(source, raw)
    write_xml(vtkMetaImageReader(file_name=str(header))(), vtkXMLImageDataWriter, "head-ct.vti")

gray = (vtkJPEGReader(file_name=str(args.data / "masonry-wide.jpg")) >> vtkImageLuminance())()
vtkPNGWriter(file_name=str(out / "masonry.png"), input_data=gray).Write()

fields = ["economy (mpg)", "weight (lb)", "0-60 mph (s)", "cylinders"]
with (args.data / "cars.csv").open(newline="") as source:
    cars = [[row["name"], *(float(row[k]) for k in fields)] for row in csv.DictReader(source)]
(out / "cars.json").write_text(json.dumps({"columns": ["name", *fields], "rows": cars}, separators=(",", ":")) + "\n")


def lorenz(t, state):
    x, y, z = state
    return 10 * (y - x), x * (28 - z) - y, x * y - 8 * z / 3


times = np.arange(0, 600, 0.0125)
samples = solve_ivp(lorenz, (0, 600), (1, 1, 1), method="DOP853", t_eval=times,
                    rtol=1e-8, atol=1e-10).y.T[800:].copy()
# Store all sample positions and connect a short segment for the overlay.
line = vtkCellArray(offsets=[0, 2050], connectivity=np.arange(2050))
trajectory = vtkPolyData(points=samples, lines=line)
write_xml(trajectory, vtkXMLPolyDataWriter, "lorenz-samples.vtp")
