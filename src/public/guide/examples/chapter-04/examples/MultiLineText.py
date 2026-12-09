#!/usr/bin/env python3
#
# This example demonstrates the use of multiline 2D text using
# vtkTextMappers. It shows several justifications as well as
# single-line and multiple-line text inputs.
#

from vtkmodules.vtkRenderingCore import (
    vtkActor2D,
    vtkCoordinate,
    vtkPolyDataMapper2D,
    vtkProperty2D,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTextMapper,
    vtkTextProperty,
)
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkCommonCore import vtkPoints

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingFreeType  # noqa: F401

# Reuse the font settings while giving each label its own text property.
single_line = dict(font_family="Arial", font_size=14, bold=False, italic=False, shadow=False)
multi_line = dict(single_line, bold=True, italic=True, shadow=True, line_spacing=0.8)

# The text is on a single line and bottom-justified.
single_line_text_b = vtkTextMapper(
    input="Single line (bottom)",
    text_property=vtkTextProperty(**single_line, vertical_justification="Bottom", color=(1, 0, 0)),
)
single_line_text_actor_b = vtkActor2D(mapper=single_line_text_b, position=(0.05, 0.85))
single_line_text_actor_b.position_coordinate.coordinate_system = "NormalizedDisplay"

# The text is on a single line and center-justified (vertical).
single_line_text_c = vtkTextMapper(
    input="Single line (centered)",
    text_property=vtkTextProperty(**single_line, vertical_justification="Centered", color=(0, 1, 0)),
)
single_line_text_actor_c = vtkActor2D(mapper=single_line_text_c, position=(0.05, 0.75))
single_line_text_actor_c.position_coordinate.coordinate_system = "NormalizedDisplay"

# The text is on a single line and top-justified.
single_line_text_t = vtkTextMapper(
    input="Single line (top)",
    text_property=vtkTextProperty(**single_line, vertical_justification="Top", color=(0, 0, 1)),
)
single_line_text_actor_t = vtkActor2D(mapper=single_line_text_t, position=(0.05, 0.65))
single_line_text_actor_t.position_coordinate.coordinate_system = "NormalizedDisplay"

# The text is on multiple lines and left- and top-justified.
text_mapper_l = vtkTextMapper(
    input="This is\nmulti-line\ntext output\n(left-top)",
    text_property=vtkTextProperty(
        **multi_line, justification="Left", vertical_justification="Top",
        color=(1, 0, 0),
    ),
)
text_actor_l = vtkActor2D(mapper=text_mapper_l, position=(0.05, 0.5))
text_actor_l.position_coordinate.coordinate_system = "NormalizedDisplay"

# The text is on multiple lines and center-justified (both horizontal
# and vertical).
text_mapper_c = vtkTextMapper(
    input="This is\nmulti-line\ntext output\n(centered)",
    text_property=vtkTextProperty(
        **multi_line, justification="Centered", vertical_justification="Centered",
        color=(0, 1, 0),
    ),
)
text_actor_c = vtkActor2D(mapper=text_mapper_c, position=(0.5, 0.5))
text_actor_c.position_coordinate.coordinate_system = "NormalizedDisplay"

# The text is on multiple lines and right- and bottom-justified.
text_mapper_r = vtkTextMapper(
    input="This is\nmulti-line\ntext output\n(right-bottom)",
    text_property=vtkTextProperty(
        **multi_line, justification="Right", vertical_justification="Bottom",
        color=(0, 0, 1),
    ),
)
text_actor_r = vtkActor2D(mapper=text_mapper_r, position=(0.95, 0.5))
text_actor_r.position_coordinate.coordinate_system = "NormalizedDisplay"

# Draw the grid to demonstrate the placement of the text.
pts = vtkPoints()
pts.InsertNextPoint(0.05, 0.0, 0.0)
pts.InsertNextPoint(0.05, 1.0, 0.0)
pts.InsertNextPoint(0.5, 0.0, 0.0)
pts.InsertNextPoint(0.5, 1.0, 0.0)
pts.InsertNextPoint(0.95, 0.0, 0.0)
pts.InsertNextPoint(0.95, 1.0, 0.0)
pts.InsertNextPoint(0.0, 0.5, 0.0)
pts.InsertNextPoint(1.0, 0.5, 0.0)
pts.InsertNextPoint(0.00, 0.85, 0.0)
pts.InsertNextPoint(0.50, 0.85, 0.0)
pts.InsertNextPoint(0.00, 0.75, 0.0)
pts.InsertNextPoint(0.50, 0.75, 0.0)
pts.InsertNextPoint(0.00, 0.65, 0.0)
pts.InsertNextPoint(0.50, 0.65, 0.0)

lines = vtkCellArray()
for i in range(0, 14, 2):
    lines.InsertNextCell(2)
    lines.InsertCellPoint(i)
    lines.InsertCellPoint(i + 1)

grid = vtkPolyData(points=pts, lines=lines)

norm_coords = vtkCoordinate(coordinate_system="NormalizedViewport")

grid_mapper = vtkPolyDataMapper2D(transform_coordinate=norm_coords)
grid >> grid_mapper
grid_actor = vtkActor2D(mapper=grid_mapper, property=vtkProperty2D(color=(0.1, 0.1, 0.1)))

# Create the Renderer, RenderWindow, and RenderWindowInteractor
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(1200, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderer
renderer.AddViewProp(text_actor_l)
renderer.AddViewProp(text_actor_c)
renderer.AddViewProp(text_actor_r)
renderer.AddViewProp(single_line_text_actor_b)
renderer.AddViewProp(single_line_text_actor_c)
renderer.AddViewProp(single_line_text_actor_t)
renderer.AddViewProp(grid_actor)

renderer.active_camera.Zoom(1.5)

interactor.Initialize()
render_window.Render()
interactor.Start()
