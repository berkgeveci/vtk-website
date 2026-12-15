---
layout: page
title: WebGPU gallery
description: Explore lighting, surface materials and transparency in seven live VTK scenes, then browse the full-resolution figures and download the examples.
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

Compare how a surface responds to light, look through overlapping structures, or follow the flow through an artery. Each figure links to its full-resolution image. The source programs, VTK revisions and dataset credits are collected with each group.

<nav class="figure-sections" aria-label="Figure collections">

[Surface materials](#pbr-vtk10) · [Material samples](#pbr-materials) · [Medical surfaces](#pbr-medical) · [Transparency](#deep-framebuffer) · [Blood flow](#blood-flow)

</nav>

<!--@include: ./_webgpu-figures.inc-->

<div id="data"></div>

## Run the examples locally {#run-the-examples-locally}

<a :href="withBase('/webgpu-examples/examples.zip')" download>Download the Python and C++ examples</a>. The archive includes render scripts, dataset credits and a README for each demo. To fetch the inputs for the transparency examples, run this command from the extracted directory.

```sh
python3 data/fetch.py --demo deep-framebuffer
```

Scenes and figures by Sankhesh Jhaveri. [Source collection](https://github.com/sankhesh/vtk-demo-images) · [What’s new in VTK X](/whats-new/#web-rendering) · [Rendering in VTK](/features/rendering)

</WebGPUGallery>
