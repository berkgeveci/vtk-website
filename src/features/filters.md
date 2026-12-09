---
aside: false
pageClass: filters-page
description: Extract features, measure scientific data, and prepare model inputs with VTK filters. Explore reverse flow in an OpenFOAM simulation and reproduce the measurement in Python.
---

<script setup>
import { withBase } from 'vitepress'
import ReverseFlowFigure from '../.vitepress/theme/ReverseFlowFigure.vue'
</script>

# Filters

VTK and ParaView together offer **more than 850 filters** to extract features, measure quantities, and transform data across meshes, images and volumes, point clouds, graphs, and tables. Trace streamlines through a flow field, measure an organ’s volume in a segmented scan, or resample a simulation onto a regular grid for training.

<!-- Count checked 2026-12-08 against VTK d8e1143f and ParaView 5f71f595.
     Counted 782 VTK processing classes and 327 distinct filter implementations
     registered by ParaView and its bundled plugins. The sets share 220 classes,
     giving 889 distinct implementations. The rounded headline allows for
     build-dependent modules. Parallel and accelerator implementations count
     separately when they have their own class. -->

## Measure reverse flow ahead of a fin

As water approaches a blunt fin, some of it turns back along the plate and rolls into a horseshoe vortex. On a vertical slice through the nose, the streamwise velocity tells us where the water is moving upstream. Select a minimum speed to see how much of the slice meets it.

<ReverseFlowFigure />

At the zero crossing, the reverse-flow region covers **54.6 mm²**. At 10 mm/s, **12.0 mm²** remains. These are areas in one center section of the simulation. [See the horseshoe vortex in 3D](/showcases/fin)

### Reproduce the measurement in Python

Start with the unstructured grid from the [I/O example](/features/io#read-transform-and-write). The clip filter cuts each triangle where its interpolated velocity crosses the cutoff. The integration filter sums the areas of the retained pieces. A cut through the middle of a triangle contributes only the fraction inside the region.

<<< @/public/examples/reverse-flow-area.py{python}

With VTK and NumPy installed, save the two files together and run `python reverse-flow-area.py`. The script prints the four measurements shown in the figure. [Clipping reference](https://vtk.org/doc/nightly/html/classvtkClipDataSet.html) · [Integration reference](https://vtk.org/doc/nightly/html/classvtkIntegrateAttributes.html)

<a :href="withBase('/examples/reverse-flow-area.py')" download>Download the Python script</a> · <a :href="withBase('/ecosystem/blunt-fin-section.vtu')" download>Download the blunt-fin section (.vtu)</a>

## Choose filters by the result you need

### Extract a surface or region

A **slice** exposes the interior of a volume. A **contour** follows a field value, such as a stress level or a temperature. A **threshold** selects whole cells by their values, which is useful for extracting cells with a particular material ID. For a segmented CT or MRI, Surface Nets turns integer voxel labels into polygonal anatomy and gives neighboring structures a shared boundary. [Surface Nets for label maps](https://vtk.org/doc/nightly/html/classvtkSurfaceNets3D.html)

### Derive a field or track motion

Compute gradients of a velocity field to obtain vorticity or the Q-criterion. Seed streamlines to see how flow turns around an obstacle at one instant. When the field changes with time, trace particles through successive steps to recover their paths. The distinction matters in ocean currents, where an eddy can move as it carries water. [Velocity gradients](https://vtk.org/doc/nightly/html/classvtkGradientFilter.html) · [Particle paths](https://vtk.org/doc/nightly/html/classvtkParticlePathFilter.html)

### Bring datasets onto common sample locations

Probe a CFD mesh at measured sensor positions, or sample its velocity onto an image grid to produce fixed-shape arrays for training. Keep the validity mask so a model can distinguish a missing sample from a measured zero. For imaging, reslice a volume into the physical coordinates and spacing of a registered reference scan. Use nearest-neighbor interpolation for integer labels to preserve their identities. [Mesh-to-model example](/showcases/model-inputs) · [Image reslicing](https://vtk.org/doc/nightly/html/classvtkImageReslice.html)

### Clean geometry and reduce data size

Merge coincident points where surfaces should join, use connectivity to separate disconnected pieces, or simplify a triangle mesh before sending it to a browser. For a LiDAR survey, voxel-based downsampling combines nearby returns at a chosen spatial scale. Set that scale from the smallest feature the downstream analysis needs to resolve. [Triangle mesh decimation](https://vtk.org/doc/nightly/html/classvtkQuadricDecimation.html) · [Voxel grid for point clouds](https://vtk.org/doc/nightly/html/classvtkVoxelGrid.html)

### Quantify features and change over time

Integrate a cell field over a region to get a volume-weighted total, or divide by its volume for a spatial mean. Bin image intensities into a histogram, or compare a field’s mean and variability over a sequence of time steps. The result can be a single number, a table, or a new field on the original mesh. [Image histograms](https://vtk.org/doc/nightly/html/classvtkImageHistogram.html) · [Temporal statistics](https://vtk.org/doc/nightly/html/classvtkTemporalStatistics.html)

## Run a pipeline at the scale of the data

Connecting filters with `>>` describes a pipeline. Asking for its output runs the stages needed to produce it. In the fin example, changing the cutoff reuses the loaded mesh and updates the clip and the integral. A writer can request the same clipped geometry to save it for another analysis. [VTK pipeline guide](https://book.vtk.org/en/latest/VTKBook/04Chapter4.html)

Many VTK filters use CPU threads. On a partitioned mesh, filters that need neighboring cells can use ghost layers across partition boundaries. Tack also provides device-resident operations such as gradients, contours, and sampling, so successive supported filters can work on a field already on the GPU. [Parallel processing](/features/parallel) · [Tack filter guide](https://kitware.github.io/tack/latest/visualization/) · [GPU performance comparisons](/whats-new/#tack-performance)

## See filters at work

<div class="data-model-examples">
  <a :href="withBase('/showcases/notch.html')">
    <img :src="withBase('/whats-new/notch-stress.webp')" alt="Stress contours around the opposing notches in a loaded plate.">
    <strong>Locate a stress concentration</strong>
    <span>Trace the contour where stress reaches twice its reference value.</span>
  </a>
  <a :href="withBase('/showcases/aden.html')">
    <img :src="withBase('/showcase/aden.webp')" alt="Streamlines curving through surface currents in the Gulf of Aden.">
    <strong>Follow an ocean current</strong>
    <span>Extract the surface layer and trace its horizontal velocity field.</span>
  </a>
  <a :href="withBase('/showcases/st-helens.html')">
    <img :src="withBase('/showcase/st-helens.webp')" alt="The breached crater of Mount St. Helens rendered from elevation samples.">
    <strong>Reconstruct volcanic terrain</strong>
    <span>Warp a grid by measured elevation to reveal the crater rim.</span>
  </a>
</div>
