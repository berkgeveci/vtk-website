#!/usr/bin/env python
"""Clip a polygonal model of a cow (Figure 5-13)."""
import os
from vtkmodules.util.execution_model import select_ports
from vtkmodules.vtkCommonDataModel import vtkPlane, vtkPolyData
from vtkmodules.vtkFiltersCore import (
    vtkClipPolyData,
    vtkCutter,
    vtkPolyDataNormals,
    vtkStripper,
    vtkTriangleFilter,
)
from vtkmodules.vtkIOGeometry import vtkBYUReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

peacock = (0.26, 0.44, 0.56)
tomato = (1.0, 0.388, 0.278)

# Read cow model and generate normals.
cow = vtkBYUReader(geometry_file_name=os.path.join(data_dir, "cow.g"))

cow_normals = vtkPolyDataNormals()
cow >> cow_normals

# Clip with a plane.
plane = vtkPlane(origin=(0.25, 0, 0), normal=(-1, -1, 0))

clipper = vtkClipPolyData(
    clip_function=plane, generate_clip_scalars=True, generate_clipped_output=True, value=0.5,
)
cow_normals >> clipper

clip_mapper = vtkPolyDataMapper(scalar_visibility=False)
clipper >> clip_mapper

back_prop = vtkProperty(diffuse_color=tomato)

clip_actor = vtkActor(
    mapper=clip_mapper, property=vtkProperty(color=peacock), backface_property=back_prop,
)

# Cut edges to close the clipped boundary.
cut_edges = vtkCutter(cut_function=plane, generate_cut_scalars=True, contour_values=[0.5])
cow_normals >> cut_edges

cut_strips = vtkStripper()
cut_edges >> cut_strips
cut_strips.update()

cut_poly = vtkPolyData(points=cut_strips.output.points, polys=cut_strips.output.lines)

cut_triangles = vtkTriangleFilter()
cut_poly >> cut_triangles

cut_mapper2 = vtkPolyDataMapper()
cut_triangles >> cut_mapper2

cut_actor = vtkActor(mapper=cut_mapper2, property=vtkProperty(color=peacock))

# Render the clipped-away portion as wireframe.
rest_mapper = vtkPolyDataMapper(scalar_visibility=False)
select_ports(clipper, 1) >> rest_mapper

rest_actor = vtkActor(mapper=rest_mapper, property=vtkProperty(representation="Wireframe"))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(clip_actor)
ren.AddActor(cut_actor)
ren.AddActor(rest_actor)

ren.ResetCamera()
ren.active_camera.Azimuth(30)
ren.active_camera.Elevation(30)
ren.active_camera.Dolly(1.5)
ren.ResetCameraClippingRange()

iren.Initialize()
ren_win.Render()
iren.Start()
