---
layout: page
title: Pythonic VTK example gallery
description: Browse mesh, image and flow visualizations and open the Python lessons that produce them.
---

<script setup>
import PythonExampleGallery from '../.vitepress/theme/PythonExampleGallery.vue'
</script>

<main class="vp-doc atlas-wrap gallery-page">

# Pythonic VTK example gallery

Each figure here answers a question with a short Python pipeline, written with VTK X’s Python API. The examples progress from building lines and surfaces to sampling fields, selecting cells, and combining filters. Start with the spring or choose any figure to open its lesson and Python script. Seven lessons also run in your browser.

<PythonExampleGallery />

## More visualizations

Browse the [WebGPU example gallery](./webgpu) for interactive scenes and rendering comparisons. The [views gallery](./views) shows the view code behind figures of real data, from a whole-body CT to a turbine stage. The [Tack dataset gallery](./tack) shows how mesh topology and fields shape an analysis. The [VTK and trame gallery](./trame) shows how browser controls drive VTK pipelines. Explore scientific datasets in the [VTK showcases](/showcases/), browse the [VTK Examples catalog](https://examples.vtk.org/) or visit the [ParaView Gallery](https://www.paraview.org/gallery/).

If you have a visualization to share, post it on the [VTK Discourse Forum](https://discourse.vtk.org).

</main>

<style scoped>
.gallery-page { padding-block: clamp(2rem, 5vw, 4rem); }
</style>
