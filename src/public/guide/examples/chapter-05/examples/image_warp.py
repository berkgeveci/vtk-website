#!/usr/bin/env python
"""Warp an image by scalar luminance and merge data (Section 5.1)."""
import os
from vtkmodules.vtkFiltersCore import vtkMergeFilter
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkImageDataGeometryFilter
from vtkmodules.vtkIOImage import vtkBMPReader
from vtkmodules.vtkImagingColor import vtkImageLuminance
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read a BMP image and compute luminance.
reader = vtkBMPReader(file_name=os.path.join(data_dir, "masonry.bmp"))

luminance = vtkImageLuminance()
reader >> luminance

geometry = vtkImageDataGeometryFilter()
luminance >> geometry

warp = vtkWarpScalar(scale_factor=-0.1)
geometry >> warp

# Merge warped geometry with original image scalars.
merge = vtkMergeFilter(geometry_connection=warp.output_port, scalars_connection=reader.output_port)

mapper = vtkDataSetMapper(scalar_range=(0, 255))
merge >> mapper

actor = vtkActor(mapper=mapper)

# Rendering.
ren = vtkRenderer(background=(0.1, 0.2, 0.4))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(actor)
ren.ResetCamera()
ren.active_camera.Azimuth(20)
ren.active_camera.Elevation(30)
ren.ResetCameraClippingRange()
ren.active_camera.Zoom(1.4)

iren.Initialize()
ren_win.Render()
iren.Start()
