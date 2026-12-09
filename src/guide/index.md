---
title: VTK User’s Guide
description: Read the VTK User’s Guide, from your first visualization pipeline to writing a filter. Includes chapter examples, data and the complete print edition.
pageClass: book-contents
---

# VTK User’s Guide

<div class="book-opening">
<div>

Build a visualization from its data to its final image. The guide follows real pipelines through VTK, with figures, source code and datasets you can use to reproduce the results.

[Start with Chapter 1](./welcome) · [Print edition (PDF)](/guide/VTKUsersGuide.pdf)

</div>
<figure>
<a href="./visualization.html#contouring"><img src="./figures/Figure_5-2.png" alt="Colored isosurfaces nested inside a sampled volume."></a>
<figcaption>Five contours of a quadric. <a href="./visualization.html#contouring">Figure 5–2</a></figcaption>
</figure>
</div>

## Part I · An Introduction to VTK

1. [Welcome](./welcome) — Make a cut through a sphere and inspect the result.
2. [Installation](./installation) — Install Python packages or configure a C++ build.
3. [System Overview](./system-overview) — Follow a dataset through the rendering engine, then [assemble a scene with views and representations](./system-overview#views-and-representations).

[From C++ and classic Python to Pythonic VTK](./pythonic-vtk) — Translate an existing example and look up the Python equivalents of C++ properties, pipeline connections, array selections and rendering calls.

## Part II · Learn VTK by Example

4. [The Basics](./basics) — Create geometry, place the camera and light a scene.
5. [Visualization Techniques](./visualization) — Contour scalar fields, trace flow and cut meshes.
6. [Image Processing and Visualization](./image-processing) — Smooth, resample and extract features from an image.
7. [Volume Rendering](./volume-rendering) — Use color and opacity to reveal structures inside a volume.
8. [Information Visualization](./info-vis) — Lay out graphs and trees, query tables and compute statistics.
9. [Geospatial Visualization](./geospatial) — Transform coordinates and compare cartographic projections.
10. [Building Models](./building-models) — Reconstruct surfaces from points and implicit functions.
11. [Time Varying Data](./time-varying) — Request time steps and compute results across them.
12. [Reading and Writing Data](./reading-writing) — Choose a reader, preserve attributes and write the result.
13. [Interaction, Widgets and Selections](./interaction) — Turn a mouse gesture into a measurement or selection.

## Part III · VTK Developer’s Guide

14. [Contributing Code](./contributing-code) — Give a class a public contract and test it.
15. [Managing Pipeline Execution](./pipeline-execution) — Follow an update request upstream and the data back down.
16. [Interfacing to VTK Data Objects](./data-objects) — Map arrays, geometry and topology into VTK.
17. [How to Write an Algorithm for VTK](./writing-algorithms) — Implement a filter that adds an array to a mesh.
18. [Integrating with the Windowing System](./windowing) — Embed a VTK view in a GUI and route input events.
19. [Coding Resources](./coding-resources) — Find classes and file specifications, and test a round trip.

## About this edition

The 2010 eleventh edition was published by Kitware, with contributions from Kitware and Sandia National Laboratories. The Python examples in this edition target VTK 10. This web edition builds on Berk Geveci’s modernized chapter collection. Chapters 2–13 retain its text, figures and examples with revisions to the APIs, installation instructions and rendering workflows. Chapter 1 and Chapters 14–19 are new web adaptations. Each links to the original material and its printed page numbers.

The original title page lists the individual contributors. The print edition is distributed under the Creative Commons Attribution 4.0 license. [Original credits (PDF)](/guide/VTKUsersGuide.pdf#page=1) · [Publisher’s edition](https://vtk.org/vtk-users-guide/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
