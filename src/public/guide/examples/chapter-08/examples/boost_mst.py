#!/usr/bin/env python3
"""Compute and visualize a minimum spanning tree on a random graph.

Computes betweenness centrality, then finds the minimum (or maximum)
spanning tree using Kruskal's algorithm. The MST edges are highlighted
in the graph view.

Requires VTK built with Boost Graph Library support.
"""

from vtkmodules.vtkInfovisBoostGraphAlgorithms import (
    vtkBoostBrandesCentrality,
    vtkBoostKruskalMinimumSpanningTree,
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

# Compute betweenness centrality
centrality = vtkBoostBrandesCentrality()
weighted_graph = source >> centrality

# Find the maximal spanning tree (negate weights to get maximum)
mst_selection = vtkBoostKruskalMinimumSpanningTree(
    edge_weight_array_name="centrality", negate_edge_weights=True
)
selection = (weighted_graph >> mst_selection)()

# Create a graph layout view
view = vtkGraphLayoutView(
    vertex_label_array_name="centrality", vertex_label_visibility=True,
    vertex_color_array_name="centrality", color_vertices=True,
    edge_color_array_name="centrality", color_edges=True, layout_strategy="Simple 2D",
)
rep = view.AddRepresentationFromInputConnection(centrality.output_port)

# Use pedigree id selection and set MST as the selection
rep.selection_type = 2
rep.annotation_link.current_selection = selection

# Apply a theme with highlighted selection
theme = vtkViewTheme.CreateMellowTheme()
theme.line_width = 5
theme.cell_opacity = 0.99
theme.point_size = 10
theme.selected_cell_color = (1, 0, 1)
theme.selected_point_color = (1, 0, 1)
view.ApplyViewTheme(theme)
view.vertex_label_font_size = 14

view.render_window.size = (800, 800)
view.ResetCamera()
view.Render()
view.interactor.Start()
