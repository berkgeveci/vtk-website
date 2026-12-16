"""Tip vortices behind two blade-resolved wind turbines, from an AMR-Wind plotfile.

Tack reads the AMReX hierarchy (five levels, 183 million cells), contours
vorticity across every level without cracks, keeps the vortices in front of a
vertical cut along the wind, colors the cut by speed and finds the blade-shaped
cells AMR-Wind leaves to the overset blade meshes. VTK renders.

    python tack-amr-wind.py plt255900 --device cpu
"""
import argparse
import time

import numpy as np

import tack
import tack.dataset as td
from tack.interop.vtk import dataset_to_vtk
from tack.io.amrex import read_plotfile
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


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plotfile", help="an AMR-Wind plotfile folder")
    parser.add_argument("--device", default="cpu", help="Tack device: cpu, metal, cuda, ...")
    parser.add_argument("--vorticity", type=float, default=1.5, help="the level contoured, 1/s")
    parser.add_argument("--output", default="amr-wind-vortices.png")
    args = parser.parse_args()
    tack.set_default_device(args.device)

    t0 = time.perf_counter()
    amr = read_plotfile(args.plotfile, fields=["mag_vorticity", "velocity", "iblank_cell"])
    t1 = time.perf_counter()
    # A cell field contoured over the hierarchy's dual grid: watertight across levels.
    tubes = td.contour(amr, "mag_vorticity", args.vorticity)
    tubes = td.clip(tubes, td.Plane((0.0, 0.0, 25.0), (0.0, 0.0, 1.0)))     # off the ground shear
    # A vertical cut along the wind through both hubs, and the vortices in front of it,
    # within a rotor radius.
    hub, normal = (724.0, 712.0, 90.0), (0.929, -0.369, 0.0)
    tubes = td.clip(tubes, td.Plane(hub, normal))
    far = tuple(h + 75.0 * n for h, n in zip(hub, normal))
    tubes = td.clip(tubes, td.Plane(far, tuple(-n for n in normal)))
    wake = td.slice(amr, td.Plane(hub, normal))
    wake = td.clip(wake, td.Box((470.0, 250.0, 0.0), (1120.0, 1430.0, 200.0)), inside=True)
    wake.fields["speed"] = td.magnitude(wake, "velocity")
    # AMR-Wind blanks the cells the overset blade meshes cover (iblank -1).
    blades = td.extract_surface(td.threshold(amr, "iblank_cell", -1.5, -0.5))
    tack.sync()
    t2 = time.perf_counter()
    print(f"read {t1 - t0:.1f} s; Tack {t2 - t1:.1f} s: {tubes.num_cells:,} vortex triangles, "
          f"{wake.num_cells:,} cells on the cut, {blades.num_cells:,} blade faces")

    host = tack.device("cpu")
    tubes, wake, blades = (dataset_to_vtk(d.to_device(host)) for d in (tubes, wake, blades))
    speed = colors([(0, (49, 54, 149)), (0.25, (116, 173, 209)), (0.5, (240, 240, 230)),
                    (0.75, (244, 109, 67)), (1, (165, 0, 38))], 2.0, 12.0)
    mid, side, wind = np.array(hub), np.array(normal), np.array([0.369, 0.929, 0.0])
    render([actor(tubes, color=(0.93, 0.93, 0.9), specular=0.4),
            actor(wake, "speed", speed, (2.0, 12.0), cells=True, specular=0.0),
            actor(blades, color=(0.25, 0.27, 0.3))],
           args.output, (1600, 800), focal_point=tuple(mid + [0, 20, -25]),
           position=tuple(mid + 1000 * side - 280 * wind + [0, 0, 330]), view_up=(0, 0, 1),
           view_angle=25)


if __name__ == "__main__":
    main()
