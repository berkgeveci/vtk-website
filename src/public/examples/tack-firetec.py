"""A grass fire running up a ridge, from FIRETEC's terrain-following grid (SciVis 2022).

VTK reads one step of the mountain_headcurve80 run. Tack cuts the ground layer
out of the curvilinear grid, contours the plume's potential temperature, and
traces the wind from upstream through it as tubes. VTK renders.

    python tack-firetec.py mountain_headcurve80.output.30000.vts --device cpu
"""
import argparse
import time

import numpy as np
import tack
import tack.dataset as td
from tack.interop.vtk import vtk_to_dataset, dataset_to_vtk
from vtkmodules.vtkIOXML import vtkXMLStructuredGridReader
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


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("grid", help="mountain_headcurve80.output.NNNNN.vts")
p.add_argument("--device", default="cpu")
p.add_argument("--output", default="firetec.png")
args = p.parse_args()
tack.set_default_device(args.device)

t0 = time.perf_counter()
grid = vtkXMLStructuredGridReader(file_name=args.grid)()
t1 = time.perf_counter()
data = vtk_to_dataset(grid)
# Points 2 m apart across, 61 layers that follow the terrain; the box drawn
# keeps the middle 700 m across the wind.
(i0, i1, _, _, _, k1), j0, j1 = grid.extent, 75, 425
region = td.extract_extent(data, (i0, i1, j0, j1, 0, k1))
region.fields["wind"] = td.composite(region, "u", "v", "w")
ground = td.extract_extent(region, (i0, i1, j0, j1, 0, 0))        # the grass layer
warm = td.contour(region, "theta", 330.0)
hot = td.contour(region, "theta", 600.0)
# Seeds upstream of the fire, across the wind, about 10 and 40 m above the ground.
y = np.linspace(-210.0, 210.0, 15)
seeds = np.array([[-360.0, yy, h] for h in (32.0, 60.0) for yy in y])
paths = td.streamlines(region, "wind", seeds, step_size=0.25, steps=600)
region.fields["speed"] = td.magnitude(region, "wind")
paths = td.probe(region, paths, fields=["speed"])
tubes = td.tubes(paths, 2.0, fields=["speed"])
tack.sync()
t2 = time.perf_counter()
print(f"read {t1 - t0:.2f} s; Tack {t2 - t1:.2f} s: {warm.num_cells:,} + {hot.num_cells:,} plume "
      f"triangles, {paths.num_cells} paths of {paths.num_points:,} points")

host = tack.device("cpu")
ground, warm, hot, tubes = (dataset_to_vtk(d.to_device(host)) for d in (ground, warm, hot, tubes))
fuel = [(0, (58, 52, 48)), (0.25, (120, 104, 82)), (0.65, (166, 172, 118)), (1, (112, 140, 84))]
air = [(0, (200, 222, 238)), (0.5, (98, 150, 200)), (1, (26, 70, 140))]
a_ground = actor(ground, "rhof_1", colors(fuel, 0.0, 0.6), rng=(0.0, 0.6), specular=0.0)
a_warm = actor(warm, color=(0.98, 0.66, 0.32), opacity=0.28, specular=0.1)
a_hot = actor(hot, color=(0.82, 0.16, 0.08), specular=0.2)
a_tubes = actor(tubes, "speed", colors(air, 5.0, 25.0), rng=(5.0, 25.0), specular=0.3)
render([a_ground, a_hot, a_warm, a_tubes], args.output, (1600, 1400),
       focal_point=(80.0, 10.0, 60.0), position=(-900.0, -900.0, 1050.0), view_up=(0, 0, 1),
       view_angle=30)
