#!/usr/bin/env python3
"""Graph visualization colored by vertex degree.

Creates a random graph, computes vertex degree using vtkVertexDegree,
and displays the result with vertices colored and labeled by degree.
"""

from vtkmodules.vtkInfovisCore import (
    vtkRandomGraphSource,
    vtkVertexDegree,
)
from vtkmodules.vtkViewsInfovis import vtkGraphLayoutView
from vtkmodules.vtkViewsCore import vtkViewTheme
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create a random graph with edge weights
source = vtkRandomGraphSource(include_edge_weights=True)

# Compute vertex degree
degree = vtkVertexDegree()
source >> degree

# Create a graph layout view
view = vtkGraphLayoutView(
    vertex_label_array_name="VertexDegree", vertex_label_visibility=True,
    vertex_color_array_name="VertexDegree", color_vertices=True,
    edge_label_array_name="edge weight", edge_label_visibility=True,
    edge_color_array_name="edge weight", color_edges=True, layout_strategy="Simple 2D",
)
view.AddRepresentationFromInputConnection(degree.output_port)

# Apply a theme
theme = vtkViewTheme.CreateMellowTheme()
theme.line_width = 4
view.ApplyViewTheme(theme)

view.render_window.size = (800, 800)
view.ResetCamera()
view.Render()
view.interactor.Start()
