<script setup>
import PythonExampleGallery from '../.vitepress/theme/PythonExampleGallery.vue'
</script>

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

Start with a spring made from a single line, then work with points, surfaces, and the data attached to them. Later lessons combine filters to trace flow, reconstruct a scan, and visualize stress.

Each lesson includes a Python script you can download and run. Seven lessons also run in your browser.

For the gallery as written, use the VTK integration build with named `camera.pose` fields, color names in `vtkColorTransferFunction.node_values`, and rows of point IDs for `vtkPolyData` connectivity. On the December 6, 2026 wheel, assigning a pose to an existing camera silently leaves its native position and orientation unchanged. [VTK source used for the gallery](https://gitlab.kitware.com/berkgeveci/vtk/-/tree/afb41bbbb2a434b114317deb1e4f91c1a90f1e8c)

<PythonExampleGallery />

## Other ways to run VTK

- [Render the knee scan in Jupyter with trame](./jupyter). Rotate the surface in the cell output, then change the isovalue and refresh the same view.
- [Build a desktop application with C++](/getting-started/cpp) or [display a scene with vtk.js](/getting-started/javascript).
- [Explore the WebGPU example gallery](/gallery/webgpu) to compare materials, lighting and transparency in the browser.
- [Explore a scan in the browser](/whats-new/#knee-scan) with VTK.wasm.

## Read the VTK User’s Guide

The book covers the data model, filters and rendering in depth. [Complete User’s Guide](/guide/) · [Visualization techniques](/guide/visualization)

## Find a working example

For a complete application of a technique, explore the engineering, imaging and geospatial showcases, or open the view code under each figure of the views gallery. For more examples indexed by class or language, use the community catalog. [Domain showcases](/showcases/) · [Views gallery](/gallery/views) · [VTK Examples catalog](https://examples.vtk.org/site/)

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
