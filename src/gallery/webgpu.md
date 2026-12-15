---
layout: page
title: WebGPU example gallery
description: Explore materials, transparency, medical surfaces and simulated blood flow with seven interactive VTK scenes and full-resolution renders.
---

<script setup>
import { withBase } from 'vitepress'
import WebGPUExamples from '../.vitepress/theme/webgpu/WebGPUExamples.vue'
</script>

<main class="vp-doc atlas-wrap webgpu-gallery">

# WebGPU example gallery

Change the roughness of a flight helmet, look through an engine casting, or trace blood through an aorta. These examples show how VTK’s WebGPU renderer draws the surfaces of scans and simulations.

[Interactive scenes](#interactive-scenes) · [Surface materials](#pbr-vtk10) · [Material samples](#pbr-materials) · [Medical surfaces](#pbr-medical) · [Transparency](#deep-framebuffer) · [Blood flow](#blood-flow)

## Interactive scenes

Choose a scene to open the VTK.wasm viewer. Drag to rotate, then use the scene controls to change the lighting, material or transparency. The rendered figures below are available in any browser.

<WebGPUExamples />

## Surface materials in VTK X {#pbr-vtk10}

Start with the magnetic-reconnection surface. As roughness increases, the bright reflection spreads across the same folds. The helmet shows how texture maps vary the material across a single object. Select any figure in the gallery to see it at full resolution.

<WebGPUExamples section="pbr-vtk10" />

## Material samples {#pbr-materials}

Follow a row of spheres to see how roughness changes a reflection. Compare rows to see what happens when the underlying material changes from a dielectric to a metal.

<WebGPUExamples section="pbr-materials" />

## Medical surfaces {#pbr-medical}

The skull and tooth examples assign different materials to surfaces extracted from CT data. Follow the enamel in the split tooth to see how a clear coat and a translucent outer surface affect the view of the dentine.

<WebGPUExamples section="pbr-medical" />

## Transparency and depth order {#deep-framebuffer}

Start with two overlapping planes, then look for the same effect through the walls of a teapot or an engine. The Deep Water Impact comparison shows how three rendering methods handle many translucent surfaces at once.

<WebGPUExamples section="deep-framebuffer" />

## Blood flow {#blood-flow}

Streamlines show the velocity field at one instant in the aneurysm. Pathlines follow particles through the aorta as velocity changes over time. The flow calculations run on the CPU and WebGPU draws the resulting geometry.

<WebGPUExamples section="blood-flow" />

## Run the examples locally

<a :href="withBase('/webgpu-examples/examples.zip')" download>Download the Python and C++ examples</a>. The archive includes the render scripts, dataset manifest and credits. From the extracted directory, run the following to fetch the inputs for the transparency examples. Each demo’s README gives its VTK revision and rendering command.

```sh
python3 data/fetch.py --demo deep-framebuffer
```

The scenes and figures come from Sankhesh Jhaveri’s VTK WebGPU renders collection. [Source collection](https://github.com/sankhesh/vtk-demo-images) · [Rendering in VTK](/features/rendering)

</main>

<style scoped>
.webgpu-gallery { padding-block: clamp(2rem, 5vw, 4rem); }
.webgpu-gallery :deep(div[class*="language-"]) { margin-inline: 0; }
</style>
