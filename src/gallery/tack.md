---
layout: page
title: Tack dataset gallery
description: See how Tack represents and processes polyhedral meshes, higher-order fields, adaptive grids, partitioned images and particle clouds.
---

<script setup>
import { withBase } from 'vitepress'
import GalleryLightbox from '../.vitepress/theme/GalleryLightbox.vue'
import TackFigure from '../.vitepress/theme/TackFigure.vue'
import '../.vitepress/theme/tackGallery.css'
</script>

<main class="tack-gallery">
<GalleryLightbox>
<header class="tack-hero">
<div class="atlas-wrap tack-hero-inner">
<div class="tack-intro">

[VTK data model](/features/data-model)

# Tack dataset gallery

Tack’s Python dataset API processes meshes and fields on CPUs and GPUs. See how a contour bends inside a straight cell, or how particles on opposite sides of a periodic domain become neighbors.

<a class="atlas-button" href="#meshes">Browse the figures</a>

</div>

<TackFigure featured image="contour-curved.jpg" title="Three contours on a twisted mesh" script="contour.py" alt="Red, pale and blue isosurfaces weave between the bowed edges of 27 hexahedra.">The colors mark field values of −1, 0 and 1. Tack evaluates the field inside each curved cell to locate the crossings.</TackFigure>

</div>
</header>
<nav class="tack-jumps" aria-label="Dataset gallery sections">
<div class="atlas-wrap">

[Meshes](#meshes) · [Finite-element fields](#fields) · [Refinement and particles](#refinement) · [Sampling and tracing](#sampling)

</div>
</nav>
<div class="atlas-wrap tack-sections">

## Meshes and connectivity {#meshes}

Cell connectivity tells Tack which points form a face and which cells share it. It also tells a partition which cells to borrow from its neighbors.

<div class="tack-grid">

<TackFigure image="surfaces-polyhedra.jpg" title="Cut a polyhedral mesh" script="surfaces.py" alt="A cube with a rounded cutaway and red lines around its rim and outer edges.">The cells are extruded Voronoi polygons. After clipping away a ball, Tack extracts the exposed faces and marks sharp edges in red.</TackFigure>

<TackFigure image="quality-mixed.jpg" title="Inspect a mixed-cell mesh" script="quality.py" alt="Square and triangular faces on a cut-open mesh, shaded from blue to red.">Hexahedra, wedges and pyramids share faces in one mesh. The scaled Jacobian measures cell distortion. Red highlights poorer shapes in the cutaway.</TackFigure>

<TackFigure image="pieces-image.jpg" title="Split an image into eight pieces" script="pieces.py" alt="Eight colored blocks pulled apart, with translucent layers along their adjoining sides.">Each block owns the cells in its color. The translucent layers are ghost cells copied from adjacent blocks so a local calculation can use values across the boundary.</TackFigure>

</div>

## Finite-element geometry and fields {#fields}

Geometry and solution fields can use different polynomial orders. A field can also be continuous across elements or keep a separate value on each side of a shared edge.

<div class="tack-grid">

<TackFigure image="contour-high-order.jpg" title="Curve a contour inside a straight cell" script="contour.py" alt="Three curved isosurfaces inside a grid with straight outer edges.">Compare this with the opening figure. Both sample the same analytic function on 27 hexahedra. Here the geometry stays straight and the field varies as an order-four polynomial in each cell.</TackFigure>

<TackFigure image="mfem-beam.jpg" title="Bend a beam by its displacement" script="mfem_examples.py#L66" alt="A colored beam bends down from the wireframe marking its original position.">MFEM solves for displacement in a two-material beam fixed at one end. Tack uses the quadratic displacement to warp the geometry. Color shows displacement magnitude.</TackFigure>

<TackFigure image="mfem-advection.jpg" title="Carry a pulse across a periodic seam" script="mfem_examples.py#L108" alt="A red pulse reaches the right edge of a blue hexagon and reappears at the lower left.">MFEM advects the pulse in a discontinuous Galerkin field. Tack keeps the order-three coefficients for each element, including at the seam where cells are neighbors across the domain.</TackFigure>

</div>

## Refinement and particle neighborhoods {#refinement}

A simulation can put resolution where a solution changes rapidly. It can also store samples as particles and find their neighbors by distance.

<div class="tack-grid">

<TackFigure image="mfem-star.jpg" title="Follow local refinement" script="mfem_examples.py#L82" alt="A star-shaped mesh with smaller quadrilaterals clustered near the inward corners.">MFEM refines elements with large estimated error in a Poisson solve. Look for the T-junctions where a fine element meets a coarser neighbor. Tack draws the imported mesh and solution.</TackFigure>

<TackFigure image="adaptive-grids.png" title="Compare two adaptive grids" script="/examples/tack-refinement.py" alt="Nested rectangular patches on the left and quadtree leaves tracing a ring on the right.">Both start with the same 4 × 4 root grid. Block AMR overlays finer boxes, while a quadtree splits individual cells into four children. Darker cells are finer. Each region is drawn once.</TackFigure>

<TackFigure image="periodic-neighbors.png" title="Find neighbors across a boundary" script="/examples/tack-particle-neighbors.py" alt="A starred query point near the left edge has teal neighbors on both sides of the plot.">A Tack point cloud holds 600 particles in a periodic unit square. Its point locator finds 64 particles within a radius of 0.16 around the star, including particles across the right edge.</TackFigure>

</div>

## Sampling and tracing fields {#sampling}

The same dataset can answer a query at a point, supply a derivative inside a cell, or carry a particle forward in time.

<div class="tack-grid">

<TackFigure image="probe-curved.jpg" title="Sample a field on a tilted plane" script="probe.py" alt="A colored plane crosses a bowed wireframe mesh and ends at its boundary.">For each sample, Tack finds the curved cell that contains it and evaluates the field there. The edge shows where the plane leaves the mesh.</TackFigure>

<TackFigure image="gradients-high-order.jpg" title="See where a field changes fastest" script="gradients.py" alt="An isosurface colored by gradient magnitude inside a coarse hexahedral mesh.">Every point on the surface has the same scalar value. Its color shows the magnitude of the gradient, evaluated within each element using the field’s polynomial representation.</TackFigure>

<TackFigure image="pathlines-curved.jpg" title="Trace particles through an unsteady flow" script="pathlines.py" alt="Colored tubes wind through a curved wireframe volume.">Sixteen particles start on a lattice. As the velocity field changes over 60 time intervals, Tack advances the particles and records their paths. Color marks time along each tube.</TackFigure>

</div>

## Reproduce the figures {#examples}

The mesh and field renders come from Kitware’s Tack examples. Tack computes the geometry and VTK renders it. The beam, periodic pulse and star use solutions from MFEM. Each caption links to the Python script for that figure. [Tack gallery source at the illustrated revision](https://github.com/Kitware/tack/tree/892054153695b88423db43f7604f9892c3ca0313/docs/gallery) · <a :href="withBase('/gallery/tack/Tack-LICENSE.txt')">Tack image license</a>

The adaptive-grid comparison and particle search run on the CPU with Tack and use Matplotlib to draw the results. From a checkout of the linked Tack revision, download their scripts and run them from the checkout root.

<div class="vp-doc">

```sh
uv run --extra cpu --with matplotlib python tack-refinement.py
uv run --extra cpu --with matplotlib python tack-particle-neighbors.py
```

</div>

<a :href="withBase('/examples/tack-refinement.py')" download>Download the adaptive-grid example</a> · <a :href="withBase('/examples/tack-particle-neighbors.py')" download>Download the particle example</a> · [Use Tack in a VTK pipeline](/features/parallel#tack)

</div>
</GalleryLightbox>
</main>
