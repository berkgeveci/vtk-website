"""Sample near-wall flow on a regular grid and save arrays for training."""

from argparse import ArgumentParser

import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkProbeFilter
from vtkmodules.vtkIOXML import vtkXMLUnstructuredGridReader


def sample(path):
    flow = vtkXMLUnstructuredGridReader(file_name=path)()
    nx, ny = 168, 106
    # Coordinates are in meters. The plane is 2 mm above the plate.
    grid = vtkImageData(
        dimensions=(nx, ny, 1),
        origin=(-0.052, -0.041, 0.002),
        spacing=(0.13 / (nx - 1), 0.082 / (ny - 1), 1),
    )
    sampled = vtkProbeFilter(source_data=flow)(grid)
    velocity = np.asarray(sampled.point_data["Velocity"]).reshape(ny, nx, 3)
    valid = np.asarray(sampled.point_data["vtkValidPointMask"]).reshape(ny, nx).astype(bool)
    speed = np.linalg.norm(velocity, axis=-1)
    return velocity, speed, valid, grid.origin, grid.spacing


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mesh", help="path to blunt-fin-near-wall.vtu")
    parser.add_argument("--output", default="fin-model-inputs.npz")
    args = parser.parse_args()

    velocity, speed, valid, origin, spacing = sample(args.mesh)
    np.savez_compressed(
        args.output, velocity=velocity, speed=speed, valid=valid, origin=origin, spacing=spacing
    )
    print(f"{np.count_nonzero(valid):,} of {valid.size:,} samples lie in the fluid mesh")
