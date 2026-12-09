#!/usr/bin/env python3
"""Compute and visualize betweenness centrality on a random graph.

Uses Brandes' algorithm via vtkBoostBrandesCentrality to compute
betweenness centrality for vertices and edges, then visualizes the
result with color indicating centrality values.

Requires VTK built with Boost Graph Library support.
"""

from vtkmodules.vtkInfovisBoostGraphAlgorithms import (
    vtkBoostBrandesCentrality,
)
from vtkmodules.vtkInfovisCore import vtkRandomGraphSource
from vtkmodules.vtkViewsInfovis import vtkGraphLayoutView
from vtkmodules.vtkViewsCore import vtkViewTheme
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create a random undirected graph
source = vtkRandomGraphSource(
    directed=False,
    number_of_vertices=50,
    edge_probability=0.01,
    use_edge_probability=True,
    allow_parallel_edges=True,
    allow_self_loops=True,
    start_with_tree=True,
)

# Compute betweenness centrality using Brandes' algorithm
centrality = vtkBoostBrandesCentrality()
source >> centrality

# Create a graph layout view
view = vtkGraphLayoutView(
    vertex_label_array_name="centrality", vertex_label_visibility=True,
    vertex_color_array_name="centrality", color_vertices=True,
    edge_color_array_name="centrality", color_edges=True, layout_strategy="Simple 2D",
)
view.AddRepresentationFromInputConnection(centrality.output_port)

# Apply a theme
theme = vtkViewTheme.CreateMellowTheme()
theme.line_width = 5
theme.point_size = 10
theme.cell_opacity = 1
view.ApplyViewTheme(theme)

view.render_window.size = (800, 800)
view.ResetCamera()
view.Render()
view.interactor.Start()
