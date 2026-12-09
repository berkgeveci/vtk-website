#!/usr/bin/env python
"""Extract portions of an unstructured grid (Section 5.5)."""
import os
from vtkmodules.vtkCommonCore import vtkLookupTable
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter, vtkPolyDataNormals
from vtkmodules.vtkFiltersExtraction import vtkExtractUnstructuredGrid
from vtkmodules.vtkFiltersGeneral import vtkWarpVector
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkIOLegacy import vtkDataSetReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read unstructured grid data.
reader = vtkDataSetReader(
    file_name=os.path.join(data_dir, "blow.vtk"),
    scalars_name="thickness9",
    vectors_name="displacement9",
)
reader.update()

# Warp by displacement.
warp = vtkWarpVector()
reader >> warp

# Extract the mold (regions 0 and 1).
connect = vtkConnectivityFilter(extraction_mode="SpecifiedRegions")
warp >> connect
connect.AddSpecifiedRegion(0)
connect.AddSpecifiedRegion(1)

mold_mapper = vtkDataSetMapper(scalar_visibility=False)
reader >> mold_mapper

mold_actor = vtkActor(
    mapper=mold_mapper,
    property=vtkProperty(color=(0.2, 0.2, 0.2), representation="Wireframe"),
)

# Extract the parison (region 2).
connect2 = vtkConnectivityFilter(extraction_mode="SpecifiedRegions")
warp >> connect2
connect2.AddSpecifiedRegion(2)

# Extract a subset of cells.
extract_grid = vtkExtractUnstructuredGrid(cell_clipping=True, cell_minimum=0, cell_maximum=23)
connect2 >> extract_grid

parison = vtkGeometryFilter()
extract_grid >> parison

normals2 = vtkPolyDataNormals(feature_angle=60)
parison >> normals2

lut = vtkLookupTable(hue_range=(0.0, 0.66667))

parison_mapper = vtkPolyDataMapper(lookup_table=lut, scalar_range=(0.12, 1.0))
normals2 >> parison_mapper

parison_actor = vtkActor(mapper=parison_mapper)

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(1000, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(parison_actor)
ren.AddActor(mold_actor)

ren.ResetCamera()
ren.active_camera.Azimuth(60)
ren.active_camera.Roll(-90)
ren.active_camera.Dolly(2)
ren.ResetCameraClippingRange()

iren.Initialize()
ren_win.Render()
iren.Start()
