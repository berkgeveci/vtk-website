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

Choose a figure to open its lesson, inspect the data and download the Python script. Six lessons also let you change the pipeline directly in your browser.

<PythonExampleGallery />

## More visualizations

Explore scientific datasets in the [VTK showcases](/showcases/), browse the [VTK Examples catalog](https://examples.vtk.org/) or visit the [ParaView Gallery](https://www.paraview.org/gallery/).

If you have a visualization to share, post it on the [VTK Discourse Forum](https://discourse.vtk.org).

</main>

<style scoped>
.gallery-page { padding-block: clamp(2rem, 5vw, 4rem); }
</style>
