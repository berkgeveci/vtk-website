import { defineConfig } from 'vitepress'
import { showcases } from './theme/showcases'

const projectSidebar = [
  {
    text: 'About VTK',
    items: [
      { text: 'Project overview', link: '/about/' },
      { text: 'History', link: '/about/history' },
      { text: 'Contributors', link: '/about/contributors' },
      { text: 'License', link: '/about/license' },
      { text: 'Citing VTK', link: '/about/citing' },
      { text: 'Logo downloads', link: '/about/logo' }
    ]
  },
  {
    text: 'Participate',
    items: [
      { text: 'Community and help', link: '/community/' },
      { text: 'Contributing', link: '/community/contributing' },
      { text: 'Events', link: '/community/events' },
      { text: 'Professional support', link: '/community/services' }
    ]
  },
  {
    text: 'Ecosystem',
    link: '/ecosystem/',
    collapsed: true,
    items: [
      { text: 'ParaView', link: '/ecosystem/paraview' },
      { text: '3D Slicer', link: '/ecosystem/slicer' },
      { text: 'Point Cloud Library', link: '/ecosystem/point-cloud-library' },
      { text: 'GeoVista', link: '/ecosystem/geovista' },
      { text: 'PyVista', link: '/ecosystem/pyvista' },
      { text: 'vedo', link: '/ecosystem/vedo' },
      { text: 'vtk.js', link: '/ecosystem/vtk-js' },
      { text: 'trame', link: '/ecosystem/trame' }
    ]
  }
]

// https://vitepress.dev/reference/site-config
export default defineConfig({
  base: process.env.VTK_SITE_BASE || '/',
  title: "VTK",
  description: "The Visualization Toolkit (VTK) is open source software for manipulating and displaying scientific data. It comes with state-of-the-art tools for 3D rendering.",
  themeConfig: {
    logo: { src: '/vtk-logo.png', alt: 'VTK home' },
    siteTitle: false,
    search: { provider: 'local' },
    nav: [
      {
        text: 'Explore',
        activeMatch: '^/(showcases|features|whats-new)(/|$)',
        items: [
          { text: 'Showcases', link: '/showcases/' },
          { text: 'Capabilities', link: '/features/' },
          { text: 'What’s new', link: '/whats-new/' }
        ]
      },
      { text: 'Learn', link: '/learn/', activeMatch: '^/(learn|getting-started|gallery)(/|$)' },
      { text: 'User’s Guide', link: '/guide/', activeMatch: '^/guide(/|$)' },
      { text: 'API Reference', link: '/docs/api', activeMatch: '^/docs/api(?:\\.html)?/?$' },
      { text: 'Project', link: '/about/', activeMatch: '^/(about|community|ecosystem)(/|$)' },
      { text: 'Get VTK', link: '/download/' }
    ],
    sidebar: {
      '/learn/': [
        { text: 'Learn VTK', link: '/learn/' },
        { text: 'Write your first pipeline', link: '/learn/first-pipeline' },
        { text: 'Render in Jupyter', link: '/learn/jupyter' },
        {
          text: 'Pythonic examples',
          link: '/gallery/',
          items: [
            { text: 'CT tissue lens', link: '/learn/ct-tissue-lens' },
            { text: 'Brush car records', link: '/learn/car-parallel-coordinates' },
            { text: 'Filter periodic stripes', link: '/learn/image-spectrum' },
            { text: 'Lorenz occupancy', link: '/learn/lorenz-occupancy' },
            { text: 'Bend and twist a beam', link: '/learn/beam-vibration' },
            { text: 'Measure along a horse mesh', link: '/learn/horse-surface-path' },
            { text: 'See stress beneath a point load', link: '/learn/point-load-tensors' },
            { text: 'Trace a GPS circuit', link: '/learn/lake-gps-track' },
            { text: 'See a protein as atoms and ribbons', link: '/learn/protein-ribbons' },
            { text: 'Reconstruct the Armadillo', link: '/learn/armadillo-surface' },
            { text: 'Simplify a pine-root mesh', link: '/learn/pine-root-decimation' },
            { text: 'Measure hill curvature', link: '/learn/hill-curvature' },
            { text: 'Find a distorted mesh element', link: '/learn/mesh-quality' },
            { text: 'Count disconnected pieces', link: '/learn/mesh-connectivity' },
            { text: 'Find open boundary edges', link: '/learn/boundary-edges' },
            { text: 'Slice a surface and save the curves', link: '/learn/torus-section' },
            { text: 'Align landmarks', link: '/learn/landmark-registration' },
            { text: 'Extract surfaces from labels', link: '/learn/label-surfaces' },
            { text: 'Measure reversed flow', link: '/learn/reverse-flow-cells' },
            { text: 'Sample a terrain transect', link: '/learn/terrain-transect' },
            { text: 'Trace seeded streamlines', link: '/learn/seeded-streamlines' }
          ]
        }
      ],
      '/showcases/': [
        {
          text: 'Showcases',
          items: [
            { text: 'All showcases', link: '/showcases/' },
            ...showcases.map(({ title, link }) => ({ text: title, link }))
          ]
        }
      ],
      '/about/': projectSidebar,
      '/features/': [
        {
          text: 'Capabilities',
          items: [
            { text: 'Overview', link: '/features/' },
            { text: 'Data Model', link: '/features/data-model' },
            { text: 'I/O', link: '/features/io' },
            { text: 'Filters', link: '/features/filters' },
            { text: 'Rendering', link: '/features/rendering' },
            { text: 'Interaction', link: '/features/interaction' },
            { text: 'Charts', link: '/features/charts' },
            { text: 'Parallel Processing', link: '/features/parallel' }
          ]
        }
      ],
      '/solutions/': [
        {
          text: 'Solutions',
          items: [
            { text: 'Overview', link: '/solutions/' },
            { text: 'Medical Imaging', link: '/solutions/medical' },
            { text: 'Engineering', link: '/solutions/engineering' },
            { text: 'Geospatial', link: '/solutions/geospatial' },
            { text: 'Scientific', link: '/solutions/scientific' },
            { text: 'Web Visualization', link: '/solutions/web' }
          ]
        }
      ],
      '/ecosystem/': projectSidebar,
      '/getting-started/': [
        {
          text: 'Getting Started',
          items: [
            { text: 'Overview', link: '/getting-started/' },
            { text: 'Python', link: '/getting-started/python' },
            { text: 'C++', link: '/getting-started/cpp' },
            { text: 'JavaScript', link: '/getting-started/javascript' },
            { text: 'Frameworks', link: '/getting-started/frameworks' }
          ]
        }
      ],
      '/guide/': [
        { text: 'VTK User’s Guide', link: '/guide/' },
        {
          text: 'I. An Introduction to VTK',
          collapsed: true,
          items: [
            { text: '1. Welcome', link: '/guide/welcome' },
            { text: '2. Installation', link: '/guide/installation' },
            { text: '3. System Overview', link: '/guide/system-overview' },
            { text: 'Pythonic VTK migration guide', link: '/guide/pythonic-vtk' }
          ]
        },
        {
          text: 'II. Learn VTK by Example',
          collapsed: true,
          items: [
            { text: '4. The Basics', link: '/guide/basics' },
            { text: '5. Visualization Techniques', link: '/guide/visualization' },
            { text: '6. Image Processing', link: '/guide/image-processing' },
            { text: '7. Volume Rendering', link: '/guide/volume-rendering' },
            { text: '8. Information Visualization', link: '/guide/info-vis' },
            { text: '9. Geospatial Visualization', link: '/guide/geospatial' },
            { text: '10. Building Models', link: '/guide/building-models' },
            { text: '11. Time Varying Data', link: '/guide/time-varying' },
            { text: '12. Reading and Writing Data', link: '/guide/reading-writing' },
            { text: '13. Interaction, Widgets and Selections', link: '/guide/interaction' }
          ]
        },
        {
          text: 'III. VTK Developer’s Guide',
          collapsed: true,
          items: [
            { text: '14. Contributing Code', link: '/guide/contributing-code' },
            { text: '15. Managing Pipeline Execution', link: '/guide/pipeline-execution' },
            { text: '16. Interfacing to VTK Data Objects', link: '/guide/data-objects' },
            { text: '17. How to Write an Algorithm for VTK', link: '/guide/writing-algorithms' },
            { text: '18. Integrating with the Windowing System', link: '/guide/windowing' },
            { text: '19. Coding Resources', link: '/guide/coding-resources' }
          ]
        }
      ],
      '/docs/': [
        {
          text: 'Documentation',
          items: [
            { text: 'Documentation Hub', link: '/docs/' },
            { text: 'API Reference', link: '/docs/api' },
            { text: 'Data Formats', link: '/docs/formats' },
            { text: 'Modules', link: '/docs/modules' },
            { text: 'Building from Source', link: '/docs/building' },
            { text: 'VTK Textbook', link: '/docs/textbook' }
          ]
        }
      ],
      '/community/': projectSidebar
    },

    socialLinks: [
      { icon: 'discourse', link: 'https://discourse.vtk.org' },
      { icon: 'gitlab', link: 'https://gitlab.kitware.com/vtk/vtk' },
      { icon: 'github', link: 'https://github.com/Kitware/vtk' }
    ]
  }
})
