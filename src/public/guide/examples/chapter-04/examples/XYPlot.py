#!/usr/bin/env python3
#
# This example demonstrates the use of vtkXYPlotActor to display three
# probe lines using three different techniques. We are loading data
# using vtkMultiBlockPLOT3DReader and using vtkProbeFilter to extract
# the underlying point data along three probe lines.
#

import os

from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkProbeFilter, vtkStructuredGridOutlineFilter, vtkTubeFilter, vtkAppendPolyData
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingAnnotation import vtkXYPlotActor
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty2D,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingFreeType  # noqa: F401

# Create a PLOT3D reader and load the data.
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name=os.path.join(data_dir, "combxyz.bin"),
    q_file_name=os.path.join(data_dir, "combq.bin"),
    scalar_function_number=100,
    vector_function_number=202,
)
pl3d.update()

# vtkMultiBlockPLOT3DReader returns a vtkMultiBlockDataSet.
# Get the first block.
output = pl3d.output.GetBlock(0)

# Create a line source to use for the probe lines.
line = vtkLineSource(resolution=30)

# Move the line into place and create the probe filter. For
# vtkProbeFilter, the probe line is the input, and the underlying data
# set is the source.
trans_l1 = vtkTransform()
trans_l1.Translate(3.7, 0.0, 28.37)
trans_l1.Scale(5, 5, 5)
trans_l1.RotateY(90)
tf = vtkTransformFilter(transform=trans_l1)
line >> tf
probe = vtkProbeFilter(source_data=output)
tf >> probe

# Move the line again and create another probe filter.
trans_l2 = vtkTransform()
trans_l2.Translate(9.2, 0.0, 31.20)
trans_l2.Scale(5, 5, 5)
trans_l2.RotateY(90)
tf2 = vtkTransformFilter(transform=trans_l2)
line >> tf2
probe2 = vtkProbeFilter(source_data=output)
tf2 >> probe2

# Move the line again and create a third probe filter.
trans_l3 = vtkTransform()
trans_l3.Translate(13.27, 0.0, 33.40)
trans_l3.Scale(4.5, 4.5, 4.5)
trans_l3.RotateY(90)
tf3 = vtkTransformFilter(transform=trans_l3)
line >> tf3
probe3 = vtkProbeFilter(source_data=output)
tf3 >> probe3

# Create a vtkAppendPolyData to merge the output of the three probe
# filters into one data set.
append_f = vtkAppendPolyData()
probe >> append_f
probe2 >> append_f
probe3 >> append_f

# Create a tube filter to represent the lines as tubes. Set up the
# associated mapper and actor.
tuber = vtkTubeFilter(radius=0.1)
append_f >> tuber
line_mapper = vtkPolyDataMapper()
tuber >> line_mapper
line_actor = vtkActor(mapper=line_mapper)

# Create an xy-plot using the output of the 3 probe filters as input.
# The x-values we are plotting are arc length.
xyplot = vtkXYPlotActor(
    x_values="ArcLength", number_of_x_labels=6, title="Pressure vs. Arc Length (Zoomed View)",
    x_title="", y_title="P", x_range=(0.1, 0.35), y_range=(0.2, 0.4),
    position=(0.0, 0.67), position2=(1.0, 0.33),
    property=vtkProperty2D(color=(0, 0, 0), line_width=2),
)
xyplot.AddDataSetInputConnection(probe.output_port)
xyplot.AddDataSetInputConnection(probe2.output_port)
xyplot.AddDataSetInputConnection(probe3.output_port)
# Set text prop color
tprop = xyplot.title_text_property
tprop.color = xyplot.property.color
xyplot.axis_title_text_property = tprop
xyplot.axis_label_text_property = tprop

# Create an xy-plot using normalized arc length.
xyplot2 = vtkXYPlotActor(
    x_values="NormalizedArcLength", number_of_x_labels=6,
    title="Pressure vs. Normalized Arc Length", x_title="", y_title="P", plot_points=True,
    plot_lines=False,
    position=(0.00, 0.33), position2=(1.0, 0.33),
    property=vtkProperty2D(color=(1, 0, 0), point_size=2),
)
xyplot2.AddDataSetInputConnection(probe.output_port)
xyplot2.AddDataSetInputConnection(probe2.output_port)
xyplot2.AddDataSetInputConnection(probe3.output_port)
tprop = xyplot2.title_text_property
tprop.color = xyplot2.property.color
xyplot2.axis_title_text_property = tprop
xyplot2.axis_label_text_property = tprop

# Create an xy-plot using point index for x values.
xyplot3 = vtkXYPlotActor(
    x_values="Index", number_of_x_labels=6, title="Pressure vs. Point Id",
    x_title="Probe Length", y_title="P", plot_points=True,
    position=(0.0, 0.0), position2=(1.0, 0.33),
    property=vtkProperty2D(color=(0, 0, 1), point_size=3),
)
xyplot3.AddDataSetInputConnection(probe.output_port)
xyplot3.AddDataSetInputConnection(probe2.output_port)
xyplot3.AddDataSetInputConnection(probe3.output_port)
tprop = xyplot3.title_text_property
tprop.color = xyplot3.property.color
xyplot3.axis_title_text_property = tprop
xyplot3.axis_label_text_property = tprop

# Draw an outline of the PLOT3D data set.
outline = vtkStructuredGridOutlineFilter()
output >> outline
outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper
outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Create the Renderers, RenderWindow, and RenderWindowInteractor.
renderer = vtkRenderer(background=(0.6784, 0.8471, 0.9020), viewport=(0, 0, 0.5, 1))
renderer2 = vtkRenderer(background=(1, 1, 1), viewport=(0.5, 0.0, 1.0, 1.0))
render_window = vtkRenderWindow(size=(1200, 800))
render_window.AddRenderer(renderer)
render_window.AddRenderer(renderer2)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the geometry to the left viewport.
renderer.AddActor(outline_actor)
renderer.AddActor(line_actor)

# Add the plots to the right viewport.
renderer2.AddViewProp(xyplot)
renderer2.AddViewProp(xyplot2)
renderer2.AddViewProp(xyplot3)

# Set up the camera parameters.
cam1 = renderer.active_camera
cam1.clipping_range = (3.95297, 100)
cam1.focal_point = (8.88908, 0.595038, 29.3342)
cam1.position = (-12.3332, 31.7479, 41.2387)
cam1.view_up = (0.060772, -0.319905, 0.945498)

interactor.Initialize()
render_window.Render()
interactor.Start()
