#!/usr/bin/env python
"""Stream surface from combustor data (Figure 5-5)."""
import os
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersModeling import vtkRuledSurfaceFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read PLOT3D combustor data.
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name=os.path.join(data_dir, "combxyz.bin"),
    q_file_name=os.path.join(data_dir, "combq.bin"),
    scalar_function_number=100,
    vector_function_number=202,
)
block = pl3d().GetBlock(0)

# Rake of seed points for streamlines.
rake = vtkLineSource(point1=(15, -5, 32), point2=(15, 5, 32), resolution=21)

rake_mapper = vtkPolyDataMapper()
rake >> rake_mapper
rake_actor = vtkActor(mapper=rake_mapper)

# Generate streamlines.
sl = vtkStreamTracer(
    source_connection=rake.output_port, integrator_type="RungeKutta4",
    maximum_propagation=100, initial_integration_step=0.1,
    integration_step_unit=vtkStreamTracer.CELL_LENGTH_UNIT, integration_direction="Backward",
)
block >> sl

# Create a ruled surface from the streamlines.
scalar_surface = vtkRuledSurfaceFilter(
    offset=0, on_ratio=2, pass_lines=True, ruled_mode="PointWalk", distance_factor=30,
)
sl >> scalar_surface

mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
scalar_surface >> mapper

actor = vtkActor(mapper=mapper)

# Outline for context.
from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter

outline = vtkStructuredGridOutlineFilter()
block >> outline
outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper
outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(rake_actor)
ren.AddActor(actor)
ren.AddActor(outline_actor)

iren.Initialize()
ren_win.Render()
iren.Start()
