#!/usr/bin/env python3
"""Breadth-first search on a random graph using Boost algorithms.

Creates a random graph, performs BFS from vertex 0, and displays the
result with vertices colored and labeled by BFS distance.

Requires VTK built with Boost Graph Library support.
"""

from vtkmodules.vtkInfovisBoostGraphAlgorithms import (
    vtkBoostBreadthFirstSearch,
)
from vtkmodules.vtkInfovisCore import vtkRandomGraphSource
from vtkmodules.vtkViewsInfovis import vtkGraphLayoutView
from vtkmodules.vtkViewsCore import vtkViewTheme
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create a random graph with edge weights
source = vtkRandomGraphSource(include_edge_weights=True)

# Perform breadth-first search from vertex 0
bfs = vtkBoostBreadthFirstSearch(origin_vertex=0)
source >> bfs

# Create a graph layout view
view = vtkGraphLayoutView(
    vertex_label_array_name="BFS", vertex_label_visibility=True,
    vertex_color_array_name="BFS", color_vertices=True, edge_label_array_name="edge weight",
    edge_label_visibility=True, edge_color_array_name="edge weight", color_edges=True,
    layout_strategy="Simple 2D",
)
view.AddRepresentationFromInputConnection(bfs.output_port)

# Apply a theme
theme = vtkViewTheme.CreateMellowTheme()
theme.line_width = 5
theme.point_size = 10
view.ApplyViewTheme(theme)
view.vertex_label_font_size = 20
view.edge_label_font_size = 12

view.render_window.size = (800, 800)
view.ResetCamera()
view.Render()
view.interactor.Start()
