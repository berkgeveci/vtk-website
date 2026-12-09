"""Extract hot and cold temperature anomaly surfaces from a mantle snapshot."""

from argparse import ArgumentParser

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkStructuredGrid
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkPolyDataNormals
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter
from vtkmodules.vtkViewsScivis import vtkScivisView


def analyze(path):
    with np.load(path) as snapshot:
        latitude = np.deg2rad(snapshot["lat"])
        longitude = np.deg2rad(snapshot["lon"])
        radius = snapshot["r"] / 6371  # Distance in Earth radii.
        anomaly = snapshot["anomaly"]

    # Repeat the first longitude at the end to close the grid at the seam.
    longitude = np.r_[longitude, longitude[0] + 2 * np.pi]
    anomaly = np.concatenate((anomaly, anomaly[..., :1]), axis=2)
    lat, r, lon = np.meshgrid(latitude, radius, longitude, indexing="ij")
    xyz = np.stack(
        (r * np.cos(lat) * np.cos(lon), r * np.cos(lat) * np.sin(lon), r * np.sin(lat)),
        axis=-1,
    )
    mantle = vtkStructuredGrid(
        dimensions=(longitude.size, radius.size, latitude.size),
        points=xyz.reshape(-1, 3),
        point_data={"Temperature anomaly (K)": anomaly.ravel()},
    )

    # Compute normals on the extracted surfaces to avoid gradients at the pole.
    contours = vtkContourFilter(
        contour_values=[-300, 300], input_arrays={"scalars": "Temperature anomaly (K)"},
        compute_gradients=False, compute_normals=False,
    )
    surfaces = (mantle >> contours >> vtkPolyDataNormals(splitting=False))()
    return surfaces


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="path to mantle-010.npz")
    parser.add_argument("--output", default="mantle-anomalies.vtp")
    parser.add_argument("--view", action="store_true", help="also open an interactive view")
    args = parser.parse_args()

    surfaces = analyze(args.snapshot)
    if vtkXMLPolyDataWriter(file_name=args.output, input_data=surfaces).Write() != 1:
        raise OSError(f"Could not write {args.output}")

    if args.view:
        view = vtkScivisView(window_title="Mantle temperature anomalies")
        view.show(surfaces, color_array_name="Temperature anomaly (K)")
        view.ViewIsometric()
        view.Start()
