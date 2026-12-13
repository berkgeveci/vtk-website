<script setup lang="ts">
import { withBase } from 'vitepress'

const examples = [
  {
    slug: "ct-tissue-lens", image: "ct-tissue-lens.webp", title: "Move a tissue lens through a head CT",
    alt: "Two views of the same head scan with a spherical opening at different positions.",
    caption: "Move a spherical probe through a scan and see the tissue on the wall of the opening."
  },
  {
    slug: "car-parallel-coordinates", image: "car-parallel-coordinates.webp", title: "Brush car records in parallel coordinates",
    alt: "Orange lines highlight the cars that meet both limits on four parallel axes.",
    caption: "Brush two columns and follow the matching cars across acceleration and cylinder count."
  },
  {
    slug: "image-spectrum", image: "image-spectrum.webp", title: "Remove periodic stripes with a Fourier transform",
    alt: "The same patch of brickwork before and after removing a pair of Fourier coefficients.",
    caption: "Find the frequency of vertical stripes and remove them from a photograph."
  },
  {
    slug: "lorenz-occupancy", image: "lorenz-occupancy.webp", title: "Where does the Lorenz trajectory spend its time?",
    alt: "Two amber surfaces enclose regions of the Lorenz attractor visited with different frequencies.",
    caption: "Bin 47,200 equal-time samples and trace the regions a chaotic trajectory revisits."
  },
  {
    slug: 'beam-vibration', image: 'beam-vibration.webp', title: 'Bend and twist a cantilever beam',
    alt: 'Two vibration modes deform a beam relative to its original wireframe.',
    caption: 'Switch displacement fields and change their scale in the interactive 3D view.'
  },
  {
    slug: 'horse-surface-path', image: 'horse-surface-path.webp', title: 'Measure along a horse mesh',
    alt: 'A surface route and a straight line connect two hooves.',
    caption: 'Find the shortest route along triangle edges and compare it with the direct distance.'
  },
  {
    slug: 'point-load-tensors', image: 'point-load-tensors.webp', title: 'See stress beneath a point load',
    alt: 'Ellipsoids fan out beneath a load in two slices of a tensor field.',
    caption: 'Move a slice through the field in 3D and read the directions of principal stress.'
  },
  {
    slug: 'lake-gps-track', image: 'lake-gps-track.webp', title: 'Trace a GPS circuit of Lake Ginninderra',
    alt: 'A loop around the lake changes color with elapsed time.',
    caption: 'Connect 760 GPS fixes and compare the track length with its start-to-finish distance.'
  },
  {
    slug: 'armadillo-surface', image: 'armadillo-surface.webp', title: 'Reconstruct the Stanford Armadillo',
    alt: 'The scanned figurine as points, then as a coarse and a fine surface.',
    caption: 'Build a surface from 172,974 points and see what grid resolution does to the fingers.'
  },
  {
    slug: 'frog-anatomy', path: 'label-surfaces.html#frog-anatomy', image: 'frog-anatomy.webp',
    title: 'Isolate organs in a segmented frog', alt: 'A frog skeleton beside a close view of its heart and lungs.',
    caption: 'Extract three tissues from a single volume and control each one independently.'
  },
  {
    slug: 'kitchen-airflow', path: 'seeded-streamlines.html#kitchen-airflow', image: 'kitchen-airflow.webp',
    title: 'Follow airflow through a kitchen', alt: 'Two bundles of streamlines cross a kitchen from different seed heights.',
    caption: 'Raise the seed line at a window and measure how high the airflow carries the new paths.'
  },
  {
    slug: 'protein-ribbons', image: 'protein-ribbons.webp', title: 'See a protein as atoms and ribbons',
    alt: 'An atom cloud and a folded ribbon seen from the same angle.',
    caption: 'Use two representations of a PDB structure to trace the fold through a dense cloud of atoms.'
  },
  {
    slug: 'hill-curvature', image: 'hill-curvature.webp', title: 'Find a summit and a saddle',
    alt: 'The same hills colored first by elevation and then by Gaussian curvature.',
    caption: 'Compare the height of a point with how the ground bends around it.'
  },
  {
    slug: 'pine-root-decimation', image: 'pine-root-decimation.webp', title: 'Simplify a pine-root mesh',
    alt: 'A pine root with close views of the branch triangles at two error limits.',
    caption: 'Set an error limit on decimation and measure how many triangles the fine branches need.'
  },
  {
    slug: 'mesh-quality', image: 'mesh-quality.webp', title: 'Find a distorted mesh element',
    alt: 'An equilateral triangle beside a nearly flat triangle.',
    caption: 'Use aspect ratio to pick out the thin triangle and recover its simulation element ID.'
  },
  {
    slug: 'mesh-connectivity', image: 'mesh-connectivity.webp', title: 'Count disconnected pieces of a mesh',
    alt: 'Two teal triangles share an edge. An orange triangle sits apart.',
    caption: 'Change one point ID to join two regions, then count the cells in each piece.'
  },
  {
    slug: 'landmark-registration', image: 'landmark-registration.webp', title: 'Align two coordinate systems from landmarks',
    alt: 'Paired plots show a landmark triangle turning a quarter turn between coordinate systems.',
    caption: 'Fit a rigid transform from four landmarks and predict the position of a fifth.'
  },
  {
    slug: 'boundary-edges', image: 'boundary-edges.webp', title: 'Find the open boundary of a surface',
    alt: 'Three orange edges outline the missing face of a blue tetrahedron.',
    caption: 'Remove one face and draw the three exposed edges over the remaining surface.'
  },
  {
    slug: 'label-surfaces', image: 'label-surfaces.webp', title: 'Extract surfaces from a labeled image',
    alt: 'Turquoise and orange triangulated shells enclose two blocks of labeled samples.',
    caption: 'Extract a shell for each material and measure how image spacing changes its bounds.'
  },
  {
    slug: 'torus-section', image: 'torus-section.webp', title: 'Slice a surface and save the curves',
    alt: 'Two orange rings follow a horizontal cut through a translucent blue torus.',
    caption: 'Use a plane to cut the inner and outer walls of a torus and write both curves to disk.'
  },
  {
    slug: 'reverse-flow-cells', image: 'reverse-flow-cells.png', title: 'Measure the area of reversed flow',
    alt: 'A rust-colored patch marks the reversed-flow cells along the wall ahead of a fin.',
    caption: 'Select cells where fluid moves upstream and integrate their area.'
  },
  {
    slug: 'terrain-transect', image: 'terrain-transect.png', title: 'Sample elevation along a transect',
    alt: 'A line across a crater elevation map appears beside its sampled height profile.',
    caption: 'Sample a line across Mount St. Helens and save the elevation profile to CSV.'
  },
  {
    slug: 'seeded-streamlines', image: 'seeded-streamlines.webp', title: 'Trace streamlines from seed points',
    alt: 'Three turquoise arcs follow a rotating field from orange seed points.',
    caption: 'Move the seeds in a rotating vector field and compare the paths they trace.'
  }
]
</script>

<template>
  <ul class="example-gallery" role="list">
    <li v-for="example in examples" :key="example.slug">
      <a :href="withBase('/learn/' + (example.path ?? example.slug + '.html'))" :aria-labelledby="'lesson-' + example.slug">
        <img :src="withBase('/learn/figures/' + example.image)" :alt="example.alt" loading="lazy">
        <strong :id="'lesson-' + example.slug">{{ example.title }}</strong>
        <span>{{ example.caption }}</span>
      </a>
    </li>
  </ul>
</template>

<style scoped>
.vp-doc .example-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr));
  gap: 2rem 1.5rem;
  margin: 1.5rem 0 2.5rem;
  padding: 0;
  list-style: none;
}
.example-gallery li { min-width: 0; margin: 0; }
.example-gallery a { display: block; height: 100%; text-decoration: none; }
.example-gallery img {
  width: 100%;
  aspect-ratio: 20 / 13;
  object-fit: contain;
  background: white;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
}
.example-gallery strong {
  display: block;
  margin-top: .65rem;
  font-size: 1.1rem;
  line-height: 1.35;
  color: var(--vp-c-brand-1);
}
.example-gallery span {
  display: block;
  margin-top: .3rem;
  color: var(--vp-c-text-2);
  font-weight: 400;
  line-height: 1.5;
}
.example-gallery a:hover strong,
.example-gallery a:focus-visible strong { text-decoration: underline; text-underline-offset: 3px; }
.example-gallery a:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 4px; }
</style>
