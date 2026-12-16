"""An asteroid's crater in the ocean on a forest of octrees (LANL Deep Water Impact).

VTK reads one timestep's xRAGE pieces. Tack rebuilds the forest of octrees from
the cells' levels and centres, keeps the whole leaves the impact plane crosses
and cuts the plane through them. VTK draws two pictures: the leaves around the
crater, face on and outlined, and the density on the whole plane.

    python tack-deep-water.py pv_insitu_15159 --device cpu
"""
import argparse
import glob
import time

import numpy as np

import tack
import tack.dataset as td
from tack.interop.vtk import dataset_to_vtk, vtk_to_dataset
from vtkmodules.vtkIOXML import vtkXMLUnstructuredGridReader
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


def read_cells(folder):
    """Every piece's cells: centres (by Tack), refinement levels and fields."""
    centres, levels, fields = [], [], {k: [] for k in ("rho", "v02", "v03")}
    for name in sorted(glob.glob(f"{folder}/*.vtu")):
        grid = vtkXMLUnstructuredGridReader(file_name=name)()
        if not grid.number_of_cells:
            continue
        piece = vtk_to_dataset(grid, orient=True)
        centres.append(td.cell_centers(piece).values.numpy())
        levels.append(piece.fields["grd"].values.numpy().astype(np.int64) - 1)  # grd counts from 1
        for k in fields:
            fields[k].append(piece.fields[k].values.numpy())
    return (np.concatenate(centres), np.concatenate(levels),
            {k: np.concatenate(v) for k, v in fields.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pieces", help="folder of one timestep's .vtu pieces")
    parser.add_argument("--device", default="cpu", help="Tack device: cpu, metal, cuda, ...")
    parser.add_argument("--output", default="deep-water-octree.png")
    parser.add_argument("--overview", default="deep-water-overview.png")
    args = parser.parse_args()
    tack.set_default_device(args.device)

    t0 = time.perf_counter()
    centres, levels, fields = read_cells(args.pieces)
    t1 = time.perf_counter()
    # 200 m root cells (positions in cm) over the 46 x 28 x 24 km domain; leaves to 25 m.
    roots = td.uniform_grid((231, 141, 121), (-2.3e6, -5e5, -1.2e6), (2e4,) * 3, dtype=tack.f64)
    fields["level"] = levels.astype(np.float32)
    forest = td.OctreeDataSet.from_cells(roots, levels, centres, fields=fields)
    leaves = forest.leaves()
    leaves.fields["log_rho"] = td.log_values(leaves, "rho", base=10, min_value=1e-6)
    t2 = time.perf_counter()
    z = -1250.0                                     # the impact plane, half a finest cell off the faces
    # The whole leaves the plane crosses around the crater: kept on both sides of it.
    crossing = td.extract_geometry(leaves, td.Box((-6e5, -3.5e5, -2e5), (6e5, 6.5e5, 2e5)),
                                   boundary=True)
    for side in (1.0, -1.0):
        crossing = td.extract_geometry(crossing, td.Plane((0.0, 0.0, z), (0.0, 0.0, side)),
                                       boundary=True)
    faces = td.extract_surface(crossing)
    plane = td.slice(leaves, td.Plane((0.0, 0.0, z), (0.0, 0.0, 1.0)))
    tack.sync()
    t3 = time.perf_counter()
    print(f"read {len(centres):,} cells in {t1 - t0:.0f} s; forest of {forest.num_trees:,} trees, "
          f"{leaves.num_cells:,} leaves in {t2 - t1:.0f} s; the plane in {t3 - t2:.1f} s: "
          f"{crossing.num_cells:,} leaves around the crater")

    host = tack.device("cpu")
    faces, plane = (dataset_to_vtk(d.to_device(host)) for d in (faces, plane))
    sea = colors([(0, (252, 251, 246)), (0.35, (214, 224, 231)), (0.6, (130, 168, 196)),
                  (0.85, (42, 92, 150)), (1, (12, 42, 92))], -5.5, 0.1)    # log10 of g/cm3

    def face_on(actors, path, x0, x1, y0, y1):
        render(actors, path, (1600, round(1600 * (y1 - y0) / (x1 - x0))),
               background=(1, 1, 1), focal_point=((x0 + x1) / 2, (y0 + y1) / 2, 0.0),
               position=((x0 + x1) / 2, (y0 + y1) / 2, 5e6), view_up=(0, 1, 0),
               parallel_projection=True, parallel_scale=(y1 - y0) / 2)

    outline = actor(faces, color=(0.55, 0.6, 0.65), opacity=0.6, flat=True, wireframe=True)
    outline.position = (0.0, 0.0, 2000.0)           # in front of the faces it outlines
    face_on([actor(faces, "log_rho", sea, (-5.5, 0.1), cells=True, flat=True), outline],
            args.output, -2.6e5, 2.8e5, -2.6e5, 2.1e5)
    face_on([actor(plane, "log_rho", sea, (-5.5, 0.1), cells=True, flat=True)],
            args.overview, -2.2e6, 1.0e6, -5e5, 2.3e6)


if __name__ == "__main__":
    main()
