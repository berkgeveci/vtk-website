"""Streamlines across the six MPI pieces of an OpenFOAM run around a blunt fin.

VTK reads each processor directory as the solver wrote it (no reconstructPar).
Tack holds the six pieces as one PartitionedDataSet, traces streamlines through
them, handing each particle to the piece that holds it, and cuts the pieces to
show the partition. VTK renders each piece's cuts and paths in its own color.

    python tack-blunt-fin-pieces.py re1000 --device cpu
"""
import argparse
import os
import tempfile
import time

import numpy as np

import tack
import tack.dataset as td
from tack.interop.vtk import dataset_to_vtk, vtk_to_dataset
from vtkmodules.vtkIOGeometry import vtkOpenFOAMReader
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkRenderingCore import (vtkActor, vtkColorTransferFunction, vtkPolyDataMapper,
                                         vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401


# ── Rendering: VTK draws what Tack computed ─────────────────────────────

def colors(stops, lo, hi, log=False):
    """A color transfer function through (fraction, (r, g, b)) stops over lo..hi."""
    f = vtkColorTransferFunction()
    if log:
        f.SetScaleToLog10()
    for t, rgb in stops:
        x = lo * (hi / lo) ** t if log else lo + t * (hi - lo)
        f.AddRGBPoint(x, *(c / 255 for c in rgb))
    return f


def actor(data, array=None, lookup=None, rng=None, cells=False, color=None, opacity=1.0,
          specular=0.2, flat=False, wireframe=False, line_width=1.0):
    """An actor of a Tack dataset already converted with dataset_to_vtk."""
    mapper = vtkPolyDataMapper(input_data=data if data.IsA("vtkPolyData") else vtkGeometryFilter()(data),
                               scalar_visibility=array is not None)
    if array:
        mapper.SetScalarModeToUseCellFieldData() if cells else mapper.SetScalarModeToUsePointFieldData()
        mapper.SelectColorArray(array)
        mapper.lookup_table = lookup
        mapper.scalar_range = rng
    a = vtkActor(mapper=mapper)
    p = a.property
    if color is not None:
        p.color = color
    p.opacity, p.specular, p.specular_power, p.line_width = opacity, specular, 30, line_width
    if flat:                                   # cuts shown at their true colors, unlit
        p.ambient, p.diffuse, p.specular = 1.0, 0.0, 0.0
    if wireframe:
        p.SetRepresentationToWireframe()
    return a


def render(actors, path, size, background=(0.97, 0.97, 0.98), **camera):
    """Renders off screen and writes a PNG."""
    renderer = vtkRenderer(background=background)
    for a in actors:
        renderer.AddActor(a)
    window = vtkRenderWindow(off_screen_rendering=True, size=size, multi_samples=8)
    window.AddRenderer(renderer)
    renderer.ResetCamera()
    for key, value in camera.items():
        setattr(renderer.active_camera, key, value)
    renderer.ResetCameraClippingRange()
    window.Render()
    grab = vtkWindowToImageFilter(input=window)       # held: a port does not own its producer
    writer = vtkPNGWriter(file_name=path)
    writer.SetInputConnection(grab.GetOutputPort())   # the PNG writer is connected, then written
    writer.Write()
    print(f"wrote {path}")


def read_piece(folder):
    """One processor directory, read as its own case at its last time: the internal
    mesh's cell data and the fin's wall."""
    with tempfile.TemporaryDirectory() as tmp:
        for name in os.listdir(folder):
            os.symlink(os.path.join(folder, name), os.path.join(tmp, name))
        open(os.path.join(tmp, "piece.foam"), "w").close()
        reader = vtkOpenFOAMReader(file_name=os.path.join(tmp, "piece.foam"),
                                   create_cell_to_point=False)
        reader.UpdateInformation()
        for i in range(reader.GetNumberOfPatchArrays()):
            name = reader.GetPatchArrayName(i)
            reader.SetPatchArrayStatus(name, name in ("internalMesh", "patch/fin"))
        times = reader.GetTimeValues()
        reader.UpdateTimeStep(times.GetValue(times.GetNumberOfTuples() - 1))
        out = reader.GetOutput()
        walls = out.GetBlock(1) if out.GetNumberOfBlocks() > 1 else None
        fin = walls.GetBlock(0) if walls is not None and walls.GetNumberOfBlocks() else None
        return out.GetBlock(0), fin


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("case", help="the decomposed case folder, holding processor0, processor1, ...")
    parser.add_argument("--device", default="cpu", help="Tack device: cpu, metal, cuda, ...")
    parser.add_argument("--output", default="blunt-fin-pieces.png")
    args = parser.parse_args()
    tack.set_default_device(args.device)

    t0 = time.perf_counter()
    folders = sorted((f for f in os.listdir(args.case) if f.startswith("processor")),
                     key=lambda f: int(f[len("processor"):]))
    grids, fins = zip(*(read_piece(os.path.join(args.case, f)) for f in folders))
    t1 = time.perf_counter()
    pieces = td.PartitionedDataSet([vtk_to_dataset(g) for g in grids])
    D = 0.02                                       # the fin's thickness, m
    # Seeds across the upstream boundary layer, three fin thicknesses ahead of the nose.
    y, z = np.meshgrid(np.linspace(-0.6, 0.6, 13), [0.03, 0.08, 0.15, 0.25])
    seeds = D * np.column_stack((np.full(y.size, -3.0), y.ravel(), z.ravel()))
    # Each piece keeps the stretches of the paths it traced.
    paths = td.streamlines(pieces, "U", seeds, step_size=0.0004, steps=1500, step_unit="length")
    tubes = [td.tubes(path, 0.00015, sides=8) if path.num_cells else None for path in paths]
    # The partition, on a cut just above the plate and a crossflow cut behind the nose.
    near = td.Box((-0.16, -0.16, 0.0), (0.1, 0.16, 0.05))
    cuts = [[td.clip(td.slice(piece, plane), near, inside=True) for piece in pieces]
            for plane in (td.Plane((0.0, 0.0, 0.0012), (0.0, 0.0, 1.0)),
                          td.Plane((0.1, 0.0, 0.0), (1.0, 0.0, 0.0)))]
    tack.sync()
    t2 = time.perf_counter()
    print(f"read {t1 - t0:.1f} s; Tack {t2 - t1:.1f} s: {sum(p.num_cells for p in pieces):,} cells "
          f"in {len(pieces)} pieces, {sum(p.num_points for p in paths):,} path points; path "
          f"stretches by piece {[p.num_cells for p in paths]}")

    host = tack.device("cpu")
    tints = [(0.55, 0.75, 0.93), (0.98, 0.72, 0.45), (0.62, 0.85, 0.62), (0.95, 0.6, 0.62),
             (0.76, 0.68, 0.9), (0.95, 0.85, 0.45)]
    deep = [(0.12, 0.4, 0.75), (0.85, 0.42, 0.05), (0.18, 0.55, 0.2), (0.78, 0.15, 0.2),
            (0.45, 0.3, 0.7), (0.75, 0.6, 0.0)]
    actors = []
    for k in range(len(pieces)):
        for cut in (cuts[0][k], cuts[1][k]):
            if cut.num_cells:
                actors.append(actor(dataset_to_vtk(cut.to_device(host)), color=tints[k % 6],
                                    specular=0.0, flat=True))
        if tubes[k] is not None:
            actors.append(actor(dataset_to_vtk(tubes[k].to_device(host)), color=deep[k % 6],
                                specular=0.3))
    actors += [actor(fin, color=(0.78, 0.79, 0.81), specular=0.3) for fin in fins if fin is not None]
    focus = np.array([0.03, 0.0, 0.006])
    render(actors, args.output, (1600, 1400), focal_point=tuple(focus),
           position=tuple(focus + [-0.2, -0.15, 0.16]), view_up=(0, 0, 1), view_angle=30)


if __name__ == "__main__":
    main()
