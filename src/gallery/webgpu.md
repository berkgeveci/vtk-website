---
layout: page
title: WebGPU gallery
description: Explore materials, transparency and volume rendering in eleven live VTK scenes, then browse the full-resolution figures and download the examples.
---

<script setup>
import { withBase } from 'vitepress'
import WebGPUGallery from '../.vitepress/theme/WebGPUGallery.vue'
</script>

<WebGPUGallery>

<template #title>

# WebGPU gallery {#webgpu-example-gallery}

</template>

## Rendered examples {#gallery}

Compare how a surface responds to light, look through overlapping structures, or follow the flow through an artery. Select a figure to enlarge it. The source programs, VTK revisions and dataset credits are collected with each group.

<nav class="figure-sections" aria-label="Figure collections">

[Volumes](#volumes) · [Surface materials](#pbr-vtk10) · [Material samples](#pbr-materials) · [Medical surfaces](#pbr-medical) · [Transparency](#deep-framebuffer) · [Blood flow](#blood-flow)

</nav>

## Volume rendering {#volumes}

These scenes are ray cast in your browser by VTK’s WebGPU volume mapper. Open one to move its cutaway, change its transfer function or swing the key light around it.

<!--@include: ./_webgpu-volumes.inc-->

<!--@include: ./_webgpu-figures.inc-->

<div id="data"></div>

## About the live scenes {#about-the-live-scenes}

VTK.wasm runs VTK’s C++ classes in the page and draws through the browser’s WebGPU. The scenes need a browser with WebGPU and JavaScript Promise Integration (JSPI), such as Chrome or Edge 137 or later. A browser that has JSPI but no WebGPU falls back to WebGL 2, which draws the transparent scenes with weighted blending and leaves out volumetric scattering. A browser without JSPI shows the published stills.

The runtime is a pre-release build of VTK from December 15, 2026. Volumetric scattering, the light that lets a volume shadow itself, comes from a [change still in review](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14269) and isn’t in VTK’s weekly wheels yet.

## Run the examples locally {#run-the-examples-locally}

<a :href="withBase('/webgpu-examples/examples.zip')" download>Download the Python and C++ examples</a>. The archive includes render scripts, dataset credits and a README for each demo. To fetch the inputs for the transparency examples, run this command from the extracted directory.

```sh
python3 data/fetch.py --demo deep-framebuffer
```

Scenes and figures by Sankhesh Jhaveri. [Source collection](https://github.com/sankhesh/vtk-demo-images) · [What’s new in VTK X](/whats-new/#web-rendering) · [Rendering in VTK](/features/rendering)

</WebGPUGallery>
