---
layout: page
title: Tack dataset gallery
description: See Tack process real simulations, from polyhedral OpenFOAM meshes and MPI pieces to AMR hierarchies, octrees, particle trajectories and finite-element fields.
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

Every figure here comes from a real simulation. Tack does the computation on a CPU or GPU, and VTK reads the files and renders the result. Tack covers polyhedral meshes, MPI pieces, adaptive grids and particle paths.

<a class="atlas-button" href="#meshes">Browse the figures</a>

</div>

<TackFigure featured image="amr-wind-vortices.jpg" title="Tip vortices behind two wind turbines" script="/examples/tack-amr-wind.py" alt="White vortex tubes spiral behind two dark turbine rotors in front of a vertical cut colored by wind speed.">In an AMR-Wind simulation of the atmospheric boundary layer, overset meshes resolve the blades of two turbines. Tack contours vorticity across all five refinement levels, 183 million cells, without cracks. The cut behind the vortices shows the slower air in each wake.</TackFigure>

</div>
</header>
<nav class="tack-jumps" aria-label="Dataset gallery sections">
<div class="atlas-wrap">

[Meshes](#meshes) · [Adaptive grids](#refinement) · [Paths and particles](#paths) · [Finite-element fields](#fields) · [Reproduce the figures](#examples)

</div>
</nav>
<div class="atlas-wrap tack-sections">

## Polyhedral meshes {#meshes}

OpenFOAM meshes mix hexahedra, wedges and polyhedra. Tack reads a 21.5-million-cell export whole, repairs the cells' winding and the points it repeats, and runs its filters on every kind of cell.

<div class="tack-grid">

<TackFigure image="ahmed-polyhedra.jpg" title="Find the polyhedra in a car-body mesh" script="/examples/tack-ahmed-body.py" alt="Mesh cells behind a car body, colored from red to blue, with stair-stepped cells along the sloped rear outlined in amber.">Tack keeps the whole cells that the symmetry plane crosses behind an Ahmed body. Color shows streamwise velocity. Amber outlines the cells stored as polyhedra: the stepped layer along the slant and the rows where the mesh refines by half.</TackFigure>

<TackFigure image="ahmed-wake.jpg" title="Show the wake of a car body" script="/examples/tack-ahmed-body.py" alt="Red and blue vortex surfaces trail from the square rear of a gray car body.">Tack takes velocity gradients on every polyhedron and contours the Q criterion behind the body. The blue core is air flowing back toward the rear face. Two tubes trail downstream: a pair of counter-rotating vortices.</TackFigure>

</div>

## Adaptive grids {#refinement}

A simulation can put resolution only where the solution needs it. Tack holds block-structured AMR hierarchies and forests of octrees, and its filters run across every level at once.

<div class="tack-grid">

<TackFigure image="deep-water-octree.jpg" title="See an octree refine along a crater wall" script="/examples/tack-deep-water.py" alt="A crater cut into dark blue water, drawn as square cells that are large at depth and small along the crater wall.">A 250 m asteroid has struck the ocean. Tack rebuilds xRAGE's 82.4 million cells as 3.86 million octrees and keeps the leaves the impact plane crosses. Leaves of 200 m at depth refine to 25 m along the crater wall and the water surface.</TackFigure>

<TackFigure image="deep-water-overview.jpg" title="Cut through an asteroid impact" script="/examples/tack-deep-water.py" alt="A long channel of thin air leads down to a crater and a splash at the ocean surface.">The same moment across 32 km of the impact plane, with density on a log scale. On its way down at 45°, the asteroid left a channel of hot, thin air. Below the dome of air it pushed ahead, the crater opens in the water.</TackFigure>

</div>

## Paths and particles {#paths}

The same dataset can carry particles forward through a velocity field, or join the particles a simulation tracked into trajectories.

<div class="tack-grid">

<TackFigure image="blunt-fin-pieces.jpg" title="Trace paths across MPI pieces" script="/examples/tack-blunt-fin-pieces.py" alt="Stream tubes curl around the foot of a gray fin over a plate split into pink and blue regions.">OpenFOAM split this water flow around a blunt fin into six pieces, one per process. Tack traces streamlines through all six and hands each particle to the piece that holds it. The cuts show the pieces, and each stretch of a path takes the color of the piece that traced it.</TackFigure>

<TackFigure image="firetec.jpg" title="Trace the wind through a grass fire" script="/examples/tack-firetec.py" alt="Blue tubes sweep across a grassy ridge, converge on an orange plume climbing the slope from a dark burn scar, and lift over the crest.">A grass fire burns up a 190 m ridge on a terrain-following grid of 17.9 million cells. Tack colors the ground by fuel density, so the burned strip shows dark. It contours the plume at 330 K and 600 K and traces the wind from 30 upwind seeds.</TackFigure>

<TackFigure image="warpx-trajectories.jpg" title="Follow electrons out of a laser-struck foil" script="/examples/tack-warpx-trajectories.py" alt="Colored tubes burst outward from a dense tangle of thin gray paths at the center, some straight and some looping.">WarpX tracked 2,401 electrons from a thin foil over 1,617 steps. Tack joins each electron's positions by its id into one path and finds its peak momentum. The 60 fastest are tubes colored by momentum. The faint lines are the other paths.</TackFigure>

</div>

## Finite-element geometry and fields {#fields}

Geometry and solution fields can use different polynomial orders. A field can also be continuous across elements or keep a separate value on each side of a shared edge.

<div class="tack-grid">

<TackFigure image="mfem-beam.jpg" title="Bend a beam by its displacement" script="mfem_examples.py#L66" alt="A colored beam bends down from the wireframe marking its original position.">MFEM solves for displacement in a two-material beam fixed at one end. Tack uses the quadratic displacement to warp the geometry. Color shows displacement magnitude.</TackFigure>

<TackFigure image="mfem-advection.jpg" title="Carry a pulse across a periodic seam" script="mfem_examples.py#L108" alt="A red pulse reaches the right edge of a blue hexagon and reappears at the lower left.">MFEM advects the pulse in a discontinuous Galerkin field. Tack keeps the order-three coefficients for each element, including at the seam where cells are neighbors across the domain.</TackFigure>

<TackFigure image="mfem-star.jpg" title="Follow local refinement" script="mfem_examples.py#L82" alt="A star-shaped mesh with smaller quadrilaterals clustered near the inward corners.">MFEM refines elements with large estimated error in a Poisson solve. Look for the T-junctions where a fine element meets a coarser neighbor. Tack draws the imported mesh and solution.</TackFigure>

</div>

## Reproduce the figures {#examples}

Each caption links to the Python script that made its figure. A script reads the data with VTK, runs every analysis step with Tack on the device you choose with `--device`, and renders off screen with VTK. The scripts use Tack's main branch and a [VTK 10 Python environment](/getting-started/python#installation). The WarpX script also needs h5py.

<div class="vp-doc">

```sh
python tack-ahmed-body.py volume_1.vtu boundary_1.vtp --device cpu
python tack-deep-water.py pv_insitu_15159 --device cpu
```

</div>

The data come from these sources:

- **Ahmed body:** run 1 of [AhmedML](https://huggingface.co/datasets/neashton/ahmedml) by Ashton and colleagues, CC BY-SA 4.0.
- **Asteroid impact:** member yA31 of the [Deep Water Impact Ensemble Data Set](https://doi.org/10.25583/2588620), by Patchett and Gisler at Los Alamos National Laboratory.
- **Grass fire:** the FIRETEC run `mountain_headcurve80` from the [2022 IEEE SciVis Contest](https://sciviscontest2022.github.io/), by Los Alamos National Laboratory.
- **Wind turbines:** an AMR-Wind simulation. **Electrons:** a WarpX simulation. **Blunt fin:** an OpenFOAM run in water at a Reynolds number of 1,000, the same flow as in the [blunt fin showcase](/showcases/fin). The data for these three are not published.
- **Finite-element fields:** solutions from MFEM, rendered with Tack's [gallery scripts](https://github.com/Kitware/tack/tree/892054153695b88423db43f7604f9892c3ca0313/docs/gallery). <a :href="withBase('/gallery/tack/Tack-LICENSE.txt')">Tack image license</a>

[Use Tack in a VTK pipeline](/features/parallel#tack)

</div>
</GalleryLightbox>
</main>
