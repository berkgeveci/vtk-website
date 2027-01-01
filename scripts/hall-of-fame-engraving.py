"""Draw the engraved header of the Hall of Fame page as contours of two mirrored vortices."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkDecimatePolylineFilter, vtkStripper

WIDTH, HEIGHT, STEP = 1600, 480, 2
PETALS, DEPTH, TWIST, LEVELS = 12, 0.10, 3, 34


def rosette(x, y, center, hand):
    dx, dy = (x - center) * hand, y - HEIGHT / 2
    r = np.hypot(dx, dy) + 1e-6
    swirl = np.log(r / 100)
    petals = np.cos(PETALS * np.arctan2(dy, dx) + TWIST * swirl)
    return swirl + DEPTH * petals * np.exp(-((r / 420) ** 2))


def draw(output):
    x, y = np.meshgrid(np.arange(0, WIDTH / 2 + 1, STEP), np.arange(0, HEIGHT + 1, STEP))
    field = rosette(x, y, 170, 1) + rosette(x, y, WIDTH - 170, -1)
    image = vtkImageData(dimensions=(x.shape[1], x.shape[0], 1), spacing=(STEP, STEP, 1))
    image.GetPointData().SetScalars(numpy_to_vtk(field.ravel(), deep=True))

    contours = vtkContourFilter(input_data=image)
    contours.GenerateValues(LEVELS, *np.percentile(field, (1.5, 99)))
    lines = vtkStripper(join_contiguous_segments=True, maximum_length=100000)
    lines.SetInputConnection(contours.GetOutputPort())
    simpler = vtkDecimatePolylineFilter(target_reduction=0.55)
    simpler.SetInputConnection(lines.GetOutputPort())
    simpler.Update()

    curves = simpler.GetOutput()
    points = np.rint(vtk_to_numpy(curves.GetPoints().GetData())[:, :2] * 10).astype(int)
    ids = vtk_to_numpy(curves.GetLines().GetConnectivityArray())
    ends = vtk_to_numpy(curves.GetLines().GetOffsetsArray())
    path = ""
    for first, last in zip(ends[:-1], ends[1:]):
        line = points[ids[first:last]]
        path += "M%g %gl" % tuple(line[0] / 10)
        path += " ".join("%g %g" % tuple(step / 10) for step in np.diff(line, axis=0))
    Path(output).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" fill="none" '
        f'stroke="#d9b76e" stroke-width=".9"><path id="half" d="{path}"/>'
        f'<use href="#half" transform="matrix(-1 0 0 1 {WIDTH} 0)"/></svg>\n'
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("output", nargs="?", default="src/public/hall-of-fame/engraving.svg")
    draw(p.parse_args().output)
