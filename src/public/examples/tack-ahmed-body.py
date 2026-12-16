"""The wake of an Ahmed body and the polyhedra of its OpenFOAM mesh (AhmedML run 1).

VTK reads the 21.5 million cells as written. Tack repairs the inward-wound
polyhedra and repeated points, takes the mean velocity's gradients and the Q
criterion, contours Q in the wake, and keeps the whole cells the symmetry plane
crosses behind the body. VTK draws two pictures: the wake, and those cells face
on with the ones the file stores as polyhedra outlined.

    python tack-ahmed-body.py volume_1.vtu boundary_1.vtp --device cpu
"""
import argparse
import time

import numpy as np

import tack
import tack.dataset as td
from tack.arrays import ExtractComponent
from tack.interop.vtk import dataset_to_vtk, vtk_to_dataset
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader, vtkXMLUnstructuredGridReader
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
    parser.add_argument("volume", help="AhmedML volume_N.vtu")
    parser.add_argument("boundary", help="AhmedML boundary_N.vtp, the body's surface")
    parser.add_argument("--device", default="cpu", help="Tack device: cpu, metal, cuda, ...")
    parser.add_argument("--q", type=float, default=1.0, help="the Q criterion contoured")
    parser.add_argument("--output", default="ahmed-wake.png")
    parser.add_argument("--cells", default="ahmed-polyhedra.png")
    args = parser.parse_args()
    tack.set_default_device(args.device)

    t0 = time.perf_counter()
    grid = vtkXMLUnstructuredGridReader(file_name=args.volume)()
    for name in list(grid.cell_data.keys()):
        grid.cell_data.RemoveArray(name)
    for name in list(grid.point_data.keys()):
        if name != "UMean":
            grid.point_data.RemoveArray(name)
    # Which cells the file stores as polyhedra (VTK type 42), to outline them.
    grid.cell_data["polyhedron"] = (np.asarray(grid.GetCellTypes()) == 42).astype(np.uint8)
    body = vtkXMLPolyDataReader(file_name=args.boundary)()
    t1 = time.perf_counter()
    # OpenFOAM's export winds some polyhedra inward and repeats points along patches.
    mesh = td.merge_points(vtk_to_dataset(grid, orient=True))
    del grid
    mesh.fields["Ux"] = td.Field(td.H1(mesh), ExtractComponent(mesh.fields["UMean"].values, 0))
    mesh.fields["Q"] = td.flow_quantities(mesh, td.gradients(mesh, "UMean", at="points")).q_criterion
    # Contours of polyhedra are polygons; triangles can be clipped (Kitware/tack#678).
    wake = td.triangulate(td.contour(mesh, "Q", args.q, fields=["Ux"]))
    wake = td.clip(wake, td.Plane((0.0, 0.0, 0.0), (1.0, 0.0, 0.0)))       # behind the rear face
    wake = td.clip(wake, td.Plane((0.0, 0.0, 0.01), (0.0, 0.0, 1.0)))      # off the floor
    # The cells the symmetry plane crosses behind the body, whole: their faces are the mesh.
    near = td.extract_geometry(mesh, td.Box((-0.4, -0.02, 0.0), (0.5, 0.02, 0.6)), boundary=True)
    for side in (1.0, -1.0):
        near = td.extract_geometry(near, td.Plane((0.0, 1e-4, 0.0), (0.0, side, 0.0)),
                                   boundary=True)
    faces = td.extract_surface(near)
    polyhedra = td.extract_surface(td.threshold(near, "polyhedron", 0.5, 1.5))
    tack.sync()
    t2 = time.perf_counter()
    print(f"read {t1 - t0:.0f} s; Tack {t2 - t1:.1f} s for {mesh.num_cells:,} cells: "
          f"{wake.num_cells:,} wake triangles, {near.num_cells:,} cells on the plane, "
          f"{int(near.fields['polyhedron'].values.numpy().sum()):,} of them polyhedra")

    host = tack.device("cpu")
    wake, faces, polyhedra = (dataset_to_vtk(d.to_device(host)) for d in (wake, faces, polyhedra))
    ux = colors([(0, (49, 54, 149)), (0.25, (116, 173, 209)), (0.5, (240, 240, 230)),
                 (0.75, (244, 109, 67)), (1, (165, 0, 38))], -0.3, 1.2)
    focus = np.array([0.75, 0.0, 0.1])
    render([actor(wake, "Ux", ux, (-0.3, 1.2)), actor(body, color=(0.78, 0.79, 0.8), specular=0.5)],
           args.output, (1600, 1400), focal_point=tuple(focus),
           position=tuple(focus + [2.1, -2.1, 1.2]), view_up=(0, 0, 1), view_angle=30)
    edges = actor(faces, color=(0.15, 0.15, 0.18), opacity=0.5, flat=True, wireframe=True)
    marked = actor(polyhedra, color=(1.0, 0.72, 0.1), flat=True, wireframe=True, line_width=2.0)
    edges.position, marked.position = (0.0, -1e-3, 0.0), (0.0, -2e-3, 0.0)   # toward the camera
    x0, x1, z0, z1 = -0.25, 0.35, 0.0, 0.525
    render([actor(faces, "Ux", ux, (-0.3, 1.2), flat=True), edges, marked], args.cells,
           (1600, 1400), focal_point=((x0 + x1) / 2, 0.0, (z0 + z1) / 2),
           position=((x0 + x1) / 2, -5.0, (z0 + z1) / 2), view_up=(0, 0, 1),
           parallel_projection=True, parallel_scale=(z1 - z0) / 2)


if __name__ == "__main__":
    main()
