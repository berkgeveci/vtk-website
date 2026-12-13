# Learn VTK

A VTK pipeline can produce a measurement, a file, or a scene you can explore. These Python lessons follow the data from its source to each of those results.

## Write your first pipeline

<div class="learn-start">
<div>

Read a knee scan, connect it to a contour filter, and draw the surface where the scan intensity crosses a value you choose. Change that value and measure how the mesh changes.

[Write your first Python pipeline](./first-pipeline) · [Install VTK for Python](/getting-started/python#installation) · [Pythonic VTK in the User’s Guide](/guide/pythonic-vtk)

</div>

![Ivory knee isosurface inside the blue outline of the input scan.](/learn/figures/knee-isosurface.webp)

</div>

## Pythonic examples

Each lesson includes a downloadable script and a result you can check. The reversed-flow and terrain lessons include data to download. The other examples generate their inputs in Python.

| What would you like to do? | What you’ll learn |
| --- | --- |
| [Find a distorted mesh element](./mesh-quality) | Measure triangle quality and trace an extracted cell back to its simulation element ID. |
| [Count disconnected pieces of a mesh](./mesh-connectivity) | Use shared point IDs to find regions and count their cells. |
| [Find the open boundary of a surface](./boundary-edges) | Extract edges used by a single face and draw them on the mesh. |
| [Slice a surface and save the curves](./torus-section) | Cut with an implicit plane and connect the result to both a writer and a view. |
| [Align two coordinate systems from landmarks](./landmark-registration) | Fit a rigid transform and verify it with a held-out point. |
| [Extract surfaces from a labeled image](./label-surfaces) | Reconstruct each material boundary and measure its position in physical coordinates. |
| [Measure the area of reversed flow](./reverse-flow-cells) | Convert point data to cell data, select whole cells by a named field, and integrate their area. |
| [Sample elevation along a transect](./terrain-transect) | Supply two inputs to a probe, check sample validity, and write a NumPy table to CSV. |
| [Trace streamlines from seed points](./seeded-streamlines) | Attach a vector field to a grid and see how seed location and integration length affect the curves. |

## Other ways to run VTK

- [Render the knee scan in Jupyter with trame](./jupyter). Rotate the surface in the cell output, then change the isovalue and refresh the same view.
- [Build a desktop application with C++](/getting-started/cpp) or [display a scene with vtk.js](/getting-started/javascript).
- [Explore a scan in the browser](/whats-new/#knee-scan) with VTK.wasm.

## Read the VTK User’s Guide

The book covers the data model, filters and rendering in depth. [Complete User’s Guide](/guide/) · [Visualization techniques](/guide/visualization)

## Find a working example

For a complete application of a technique, explore the engineering, imaging and geospatial showcases. For more examples indexed by class or language, use the community catalog. [Domain showcases](/showcases/) · [VTK Examples catalog](https://examples.vtk.org/site/)

## Go deeper

To reuse a chain of filters on another dataset, read [VTK Pipelines in Python](https://www.kitware.com/vtk-pipelines-in-python/). For a mesh-based calculation, try the velocity field in [Math on Meshes](https://www.kitware.com/math-on-meshes/). Browse more [VTK technical articles](https://docs.vtk.org/en/latest/learning.html#vtk-technical-articles).

- [VTK Book](https://book.vtk.org/) for the visualization pipeline, algorithms, and data model.
- [Documentation](https://docs.vtk.org/) for installation, supported data formats, platform requirements, and parallel builds.
- [API reference](https://docs.vtk.org/en/latest/api/index.html) for C++, Python, and CMake.

<style scoped>
.learn-start {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  align-items: center;
  gap: 1.5rem;
}
.learn-start img { border-radius: 6px; }
@media (max-width: 640px) {
  .learn-start { grid-template-columns: 1fr; gap: 0; }
}
</style>
