"""Electrons driven out of a laser-struck foil, joined into trajectories by id (WarpX).

h5py reads each step's tracked electrons from WarpX's file-based openPMD output.
Tack joins them over all steps into one polyline per particle, takes each
point's momentum magnitude, finds every trajectory's peak, keeps the fastest
and draws them as tubes. VTK renders the tubes over the faint paths of all the
others.

    python tack-warpx-trajectories.py fullParticleTracker_filebased --device cpu
"""
import argparse
import glob
import time

import h5py
import numpy as np

import tack
import tack.dataset as td
from tack.algorithms import segment_reduce
from tack.interop.vtk import dataset_to_vtk
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkRenderingCore import (vtkActor, vtkColorTransferFunction, vtkPolyDataMapper,
                                         vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

ME_C = 9.1093837139e-31 * 299792458.0   # electron mass times c: momentum in units of m_e c


def read_step(path, species="ElectronsTracker"):
    """One step's tracked particles: positions (um), momenta (m_e c), ids."""
    with h5py.File(path) as f:
        step = next(iter(f["data"]))
        p = f["data"][step]["particles"][species]
        xyz = np.stack([p["position"][a][:] for a in "xyz"], 1) * 1e6
        u = np.stack([p["momentum"][a][:] for a in "xyz"], 1) / ME_C
        return xyz, u, p["id"][:]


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


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", help="folder of WarpX openpmd_*.h5 files")
    parser.add_argument("--device", default="cpu", help="Tack device: cpu, metal, cuda, ...")
    parser.add_argument("--peak", type=float, default=14.0,
                        help="keep trajectories whose momentum peaks at or above this (m_e c)")
    parser.add_argument("--output", default="warpx-trajectories.png")
    args = parser.parse_args()
    tack.set_default_device(args.device)

    files = sorted(glob.glob(f"{args.data}/openpmd_*.h5"))
    t0 = time.perf_counter()
    paths = td.Trajectories(ids="id", fields=["u"])
    for name in files:
        xyz, u, ids = read_step(name)
        paths.update(td.point_cloud(xyz, fields={"id": ids, "u": u}))
    t1 = time.perf_counter()
    lines = paths.result()
    lines.fields["momentum"] = td.magnitude(lines, "u")
    # Each trajectory's largest momentum, as a value on its line.
    peak = segment_reduce(lines.fields["momentum"].values, lines.topology.line_offsets, "max")
    lines.fields["peak"] = td.Field(td.Constant(lines.topology), peak)
    fast = td.threshold(lines, "peak", args.peak, np.inf)
    tubes = td.tubes(fast, 0.18, sides=12)
    tack.sync()
    t2 = time.perf_counter()
    print(f"{len(files)} steps read and kept in {t1 - t0:.1f} s; {lines.num_cells:,} trajectories "
          f"({lines.num_points:,} points), {fast.num_cells} at or above {args.peak:g} m_e c, "
          f"tubes in {t2 - t1:.2f} s")

    host = tack.device("cpu")
    momentum = colors([(0, (172, 188, 208)), (0.3, (72, 116, 186)), (0.65, (196, 62, 122)),
                       (1, (247, 152, 36))], 0.0, 16.0)
    others = actor(dataset_to_vtk(lines.to_device(host)), color=(0.45, 0.5, 0.58), opacity=0.22,
                   flat=True)
    render([others, actor(dataset_to_vtk(tubes.to_device(host)), "momentum", momentum, (0.0, 16.0),
                          specular=0.3)],
           args.output, (1600, 1400), focal_point=(0.0, 0.0, 4.0), position=(110.0, -85.0, 59.0),
           view_up=(0.0, 0.0, 1.0), view_angle=26)


if __name__ == "__main__":
    main()
