#!/usr/bin/env python
"""Multiple streamtubes seeded from a point cloud in office data."""
import os
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersGeometry import (
    vtkStructuredGridGeometryFilter,
)
from vtkmodules.vtkFiltersSources import vtkPointSource
from vtkmodules.vtkIOLegacy import vtkStructuredGridReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkCamera,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read structured grid CFD data.
reader = vtkStructuredGridReader(file_name=os.path.join(data_dir, "office.binary.vtk"))
reader.update()

# Seed points for multiple streamlines.
seeds = vtkPointSource(radius=0.15, center=(0.1, 2.1, 0.5), number_of_points=6)

# Streamline tracer.
streamer = vtkStreamTracer(
    source_connection=seeds.output_port, maximum_propagation=500,
    initial_integration_step=0.05, integration_step_unit=vtkStreamTracer.CELL_LENGTH_UNIT,
    integration_direction="Both", integrator_type="RungeKutta4",
)
reader >> streamer

# Wrap the streamlines with tubes.
stream_tube = vtkTubeFilter(radius=0.02, number_of_sides=12, vary_radius="VaryRadiusByVector")
streamer >> stream_tube

map_stream_tube = vtkPolyDataMapper(scalar_range=reader.output.point_data.scalars.range)
stream_tube >> map_stream_tube

stream_tube_actor = vtkActor(
    mapper=map_stream_tube, property=vtkProperty(backface_culling=True),
)

# Office geometry helper.
def make_geometry(rdr, extent, color):
    filt = vtkStructuredGridGeometryFilter(extent=extent)
    rdr >> filt
    m = vtkPolyDataMapper(scalar_visibility=False)
    filt >> m
    a = vtkActor(mapper=m, property=vtkProperty(color=color))
    return a

furniture_color = (0.59, 0.427, 0.392)
shelf_color = (0.8, 0.8, 0.6)

actors = [
    make_geometry(reader, (11, 15, 7, 9, 8, 8), furniture_color),
    make_geometry(reader, (11, 15, 10, 12, 8, 8), furniture_color),
    make_geometry(reader, (15, 15, 7, 9, 0, 8), shelf_color),
    make_geometry(reader, (15, 15, 10, 12, 0, 8), shelf_color),
    make_geometry(reader, (13, 13, 0, 4, 0, 11), shelf_color),
    make_geometry(reader, (20, 20, 0, 4, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 0, 0, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 4, 4, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 0, 4, 0, 0), shelf_color),
    make_geometry(reader, (13, 20, 0, 4, 11, 11), shelf_color),
    make_geometry(reader, (13, 13, 15, 19, 0, 11), shelf_color),
    make_geometry(reader, (20, 20, 15, 19, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 15, 15, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 19, 19, 0, 11), shelf_color),
    make_geometry(reader, (13, 20, 15, 19, 0, 0), shelf_color),
    make_geometry(reader, (13, 20, 15, 19, 11, 11), shelf_color),
    make_geometry(reader, (20, 20, 6, 13, 10, 13), (0.3, 0.3, 0.5)),
    make_geometry(reader, (0, 0, 9, 10, 14, 16), (0, 0, 0)),
    make_geometry(reader, (0, 0, 9, 10, 0, 6), (0, 0, 0)),
]

# Outline.
from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter

outline = vtkStructuredGridOutlineFilter()
reader >> outline
map_outline = vtkPolyDataMapper()
outline >> map_outline
outline_actor = vtkActor(mapper=map_outline, property=vtkProperty(color=(0, 0, 0)))

camera = vtkCamera(
    clipping_range=(0.726079, 36.3039),
    focal_point=(2.43584, 2.15046, 1.11104),
    position=(-4.76183, -10.4426, 3.17203),
    view_up=(0.0511273, 0.132773, 0.989827),
    view_angle=18.604,
)
camera.Zoom(1.2)

# Rendering.
ren = vtkRenderer(active_camera=camera, background=(0.4, 0.4, 0.5))
ren_win = vtkRenderWindow(size=(1200, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

for a in actors:
    ren.AddActor(a)
ren.AddActor(outline_actor)
ren.AddActor(stream_tube_actor)


iren.Initialize()
ren_win.Render()
iren.Start()
