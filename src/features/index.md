---
aside: false
pageClass: capabilities-overview
description: See how VTK reads, transforms, measures, and renders data from simulations, scans, and scientific measurements.
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Capabilities {#features}

VTK helps you answer questions about scientific data. Where does water turn back ahead of an obstacle? Which structures show up inside a scan? Load the data with its geometry and fields, apply filters to extract or measure what matters, then render the result or write it out for further analysis.

## Work with scientific data

<div class="data-model-examples capabilities-overview-grid">
  <a :href="withBase('/features/data-model.html')">
    <img :src="withBase('/capabilities/data-model.webp')" width="840" height="480" alt="A curved structured grid of quads beside an unstructured mesh of tetrahedra." loading="lazy">
    <strong>Data Model</strong>
    <span>Keep a scan on its voxel grid, simulation fields on their mesh, and survey returns in a point cloud. VTK also represents adaptive meshes, tables, graphs, and time series.</span>
  </a>
  <a :href="withBase('/features/io.html')">
    <img :src="withBase('/capabilities/data-io.webp')" width="840" height="480" alt="A terrain surface, a gear mesh, and a volume rendered from a medical scan." loading="lazy">
    <strong>I/O</strong>
    <span>Read solver meshes, medical scans, and elevation rasters. Write the processed data in VTK XML, VTKHDF, or another format that the next tool can read.</span>
  </a>
  <a :href="withBase('/features/filters.html')">
    <img :src="withBase('/capabilities/filters.webp')" width="840" height="480" alt="A branching orange isosurface with cyan contours on two cross-sections." loading="lazy">
    <strong>Filters</strong>
    <span>Trace streamlines, isolate a region by its field values, or sample a simulation at sensor locations. Chain filters to produce new geometry, fields, or measurements.</span>
  </a>
  <a :href="withBase('/features/rendering.html')">
    <img :src="withBase('/capabilities/rendering.webp')" width="840" height="480" alt="A shaded volume rendering reveals the interior structure of a scan." loading="lazy">
    <strong>Rendering</strong>
    <span>Show surfaces with lighting and transparency, or use color and opacity to reveal detail inside a volume. VTK X adds a WebGPU renderer, for the desktop and the browser, alongside OpenGL.</span>
  </a>
</div>

See these capabilities on real data in the galleries. The [WebGPU gallery](/gallery/webgpu) changes lighting and transparency on the same surface, the [views gallery](/gallery/views) shows scientific views with the code that drew them, the [Tack gallery](/gallery/tack) runs GPU filters on simulation meshes, and the [Pythonic example gallery](/gallery/) opens the Python lesson behind each picture.

## Explore results and run at scale

### [Custom shaders](/features/slang)

When VTK’s options don’t draw the picture you need, write that step as a short shader. Draw contour lines on terrain that stay sharp at any zoom, or carve a sphere out of a volume to see inside it. [Carve into a plasma simulation](/features/slang#cutaway)

### [Interaction](/features/interaction)

Drag a clipping plane through a volume, pick a mesh cell to inspect it, or select a region for analysis. In the knee scan explorer, moving the slice changes both the grayscale image and the cut through the 3D volume. [Try the knee scan explorer](/whats-new/#knee-scan)

### [Charts](/features/charts)

Plot a measurement over time, compare a simulation profile with sensor readings, or examine the distribution of voxel intensities. Move a line across Mount St. Helens to see how the elevation profile changes from the southern rim to the crater floor. [Explore the linked map and chart](/features/charts#crater-profile)

### [Parallel Processing](/features/parallel)

Many VTK filters use CPU threads, and MPI ranks can each process a piece of a larger dataset. Divide a knee scan among four ranks to see how the choice of cuts changes each rank’s output, or run the contour on a CPU or GPU with Tack. [Compare MPI partitions](/features/parallel#key-capabilities) · [Try the Tack pipeline](/features/parallel#tack)

## Follow a flow simulation through VTK

Water flowing along a plate can reverse direction before it reaches a blunt fin. Follow the same simulation from the original mesh to a measurement and a 3D view.

1. **Read the mesh and fields.** Load the velocity field on an unstructured cross-section of the OpenFOAM case. [Read and resample the cross-section](/features/io#read-transform-and-write)
2. **Measure the reverse flow.** Clip the cross-section where the upstream speed exceeds a cutoff, then sum the retained area. Change the cutoff to see how much of the region remains. [Try the interactive measurement](/features/filters#measure-reverse-flow-ahead-of-a-fin)
3. **See the flow in three dimensions.** Trace streamlines through the near-wall mesh and extract a vortex surface to see how the flow rolls around the fin. [Explore the showcase and run the Python](/showcases/fin)

You can also sample the velocity onto a regular grid and export NumPy arrays for training, with a mask that identifies samples inside the fluid. [Prepare model inputs from the same simulation](/showcases/model-inputs)
