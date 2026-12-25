---
layout: page
title: Views gallery
description: See scientific views and representations draw real data with WebGPU, from a CT volume with organ surfaces to shared color maps, grid axes, screen selections and overlapping volumes.
---

<script setup>
import GalleryLightbox from '../.vitepress/theme/GalleryLightbox.vue'
import TackFigure from '../.vitepress/theme/TackFigure.vue'
import '../.vitepress/theme/tackGallery.css'
</script>

<main class="tack-gallery">
<GalleryLightbox>
<header class="tack-hero">
<div class="atlas-wrap tack-hero-inner">
<div class="tack-intro">

[Views and representations](/whats-new/#views-and-representations)

# Views gallery

Views and representations add no new kind of picture. A view owns the renderer, camera, lights and scalar bars, and `view.show()` turns a dataset or pipeline into a representation that can be restyled later. Under each figure, open the view code that drew it from real data with WebGPU.

<a class="atlas-button" href="#color">Browse the figures</a>

</div>

<TackFigure featured folder="views" image="whole-body-ct.jpg" title="A CT volume and organ surfaces in one view" script="/examples/views-whole-body-ct.py" alt="A volume-rendered skeleton lies on its back with colored organs inside the rib cage and pale lungs behind the ribs.">WebGPU volume-renders the bones of a whole-body CT. <code>vtkSurfaceNets3D</code> turns 16 segmented organs into surfaces held in one multiblock dataset, and the view colors each organ through its block properties. The five lung lobes are a second, translucent representation.
<template #code>

`vtkScivisView` builds the renderer, render window, interactor and lights. For the CT, `view.show(ct, "volume", ...)` makes the volume mapper, the `vtkVolume` and its `vtkVolumeProperty`, and passes the transfer functions on. For the organs it makes a composite mapper and actor, and `body.blocks[i].color` sets that mapper's per-block display attributes.

<<< @/public/examples/views-whole-body-ct.py#view{python}

</template>
</TackFigure>

</div>
</header>
<nav class="tack-jumps" aria-label="Views gallery sections">
<div class="atlas-wrap">

[Color maps and axes](#color) · [Volumes and selection](#volumes) · [Reproduce the figures](#examples)

</div>
</nav>
<div class="atlas-wrap tack-sections">

## Color maps and axes {#color}

The view keeps one color map for each array name. Every representation that colors by that array draws through it, and one scalar bar describes them all. Annotations such as grid axes are representations too, and they follow the scene as it changes.

<div class="tack-grid two-up">

<TackFigure folder="views" image="turbine-pressure.jpg" title="Share one pressure map across a turbine" script="/examples/views-turbine.py" alt="Three quarters of a turbine annulus with three rows of blades, colored from orange at the inlet to blue at the outlet.">SU2 solved one blade passage of each row of the Aachen 1.5-stage turbine. The script turns each passage 31 times around the axis. Blades and hub are two representations colored by pressure, and the view gives both the same map and one bar. Across the stage, pressure falls from about 160 kPa ahead of the first stator to under 100 kPa behind the last.
<template #code>

Registering the map once with `view.lookup_table_manager` gives both mappers the same table, and the view draws one `vtkScalarBarActor` for it. Without a view, each mapper gets the table and its range, and the bar is one more actor to keep in step.

<<< @/public/examples/views-turbine.py#view{python}

</template>
</TackFigure>

<TackFigure folder="views" image="firetec-axes.jpg" title="Measure a grass fire with grid axes" script="/examples/views-firetec-axes.py" alt="An orange plume rises from a dark burn scar on a grassy ridge, with labeled grid walls in meters behind it.">A FIRETEC grass fire burns up a ridge at true scale. The ground is colored by the fuel that remains, and the plume is the 310 K surface of the air's potential temperature. Grid axes on the walls behind the hill label the scene in meters and resize with the data they frame.
<template #code>

`vtkGridAxesRepresentation` wraps `vtkGridAxesActor3D`. The view tells it when the bounds of the scene change, so the grid follows the data and no bounds are set by hand. The ground is colored through a map registered for `rhof_1`.

<<< @/public/examples/views-firetec-axes.py#view{python}

</template>
</TackFigure>

</div>

## Volumes and selection {#volumes}

A view can ray-cast several volumes together and composite them with surfaces. Its selector turns a region of the screen into the cells drawn there.

<div class="tack-grid two-up">

<TackFigure folder="views" image="mantle-volumes.jpg" title="Overlap two mantle fields as volumes" script="/examples/views-mantle-volumes.py" alt="A cutaway of Earth's mantle with orange hot plumes and blue bands of density anomaly around a copper core.">Two volumes share one cutaway of a convecting mantle. Orange marks rock hotter than its surroundings, and blue marks where the spin transition of iron in the rock lowers its density. WebGPU marches both volumes in one pass, so neither has to be drawn over the other. The script samples the 13-million-cell spherical shell onto a cube of 320³ points.
<template #code>

Each `view.show(..., "volume")` makes its own `vtkVolume` and `vtkVolumeProperty`, and `ColorByPointArray()` picks the array it samples. The WebGPU renderer ray-casts all the volumes in a renderer together.

<<< @/public/examples/views-mantle-volumes.py#view{python}

</template>
</TackFigure>

<TackFigure folder="views" image="ahmed-selection.jpg" title="Select the cells under a screen region" script="/examples/views-ahmed-selection.py" alt="A gray-blue car body with a translucent yellow square on its sloped rear and a text label reporting the cells selected.">The view's selector picks the 43,677 cells drawn under a square around the middle of an Ahmed body's rear slant. The view highlights them on the surface. The script extracts them, measures 366 cm² with a mean pressure coefficient of −0.24, and adds the result as a text overlay.
<template #code>

`view.selector` drives a `vtkHardwareSelector`. `SelectRegion()` reads the cell ids drawn under the square and returns a `vtkSelection` of the representation's input cells. The representation draws the selection itself, styled through its selection actor's property. `vtkTextOverlayRepresentation` wraps a `vtkTextActor`.

<<< @/public/examples/views-ahmed-selection.py#view{python}

<<< @/public/examples/views-ahmed-selection.py#select{python}

</template>
</TackFigure>

</div>

## Reproduce the figures {#examples}

Each caption links to the Python script that made its figure. The scripts use the VTK 10 Python API and run with the [preview wheels](/download/#python). Those wheels draw with OpenGL unless you ask for WebGPU, so set `VTK_FACTORY_PREFER` first to match the figures. [Use WebGPU in Python](/features/rendering#webgpu-in-python)

<div class="vp-doc">

```sh
export VTK_FACTORY_PREFER="RenderingBackend=WebGPU"
python views-whole-body-ct.py s1380_resampled.vtm
python views-turbine.py flow.vtm
python views-firetec-axes.py mountain_headcurve80.output.30000.vts
python views-mantle-volumes.py spherical010.nc
python views-ahmed-selection.py boundary_1.vtp
```

</div>

The data come from these sources:

- **Whole-body CT:** subject s1380 of the [TotalSegmentator dataset](https://zenodo.org/records/10047292) by Wasserthal and colleagues, CC BY 4.0, resampled to 3 mm by PyVista (`download_whole_body_ct_female`).
- **Turbine:** the Aachen turbine test case from the [SU2 test cases](https://github.com/su2code/TestCases), solved with SU2.
- **Grass fire:** the FIRETEC run `mountain_headcurve80` from the [2022 IEEE SciVis Contest](https://sciviscontest2022.github.io/), by Los Alamos National Laboratory.
- **Mantle:** step 10 of the mantle convection model from the [2021 IEEE SciVis Contest](https://scivis2021.netlify.app/data/).
- **Ahmed body:** run 1 of [AhmedML](https://huggingface.co/datasets/neashton/ahmedml) by Ashton and colleagues, CC BY-SA 4.0.

[Views and representations in the User’s Guide](/guide/system-overview#views-and-representations) · [Rendering in VTK](/features/rendering) · [WebGPU gallery](/gallery/webgpu)

</div>
</GalleryLightbox>
</main>
