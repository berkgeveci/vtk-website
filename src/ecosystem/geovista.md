# GeoVista

GeoVista adds cartographic coordinates and map layers to PyVista meshes. It uses PyVista and VTK to render atmospheric and oceanographic data on a globe or in a map projection.

[GeoVista documentation](https://geovista.readthedocs.io/en/stable/)

## Map ocean waves on an unstructured grid

A WAVEWATCH III sample stores wave height at the nodes of a triangular ocean grid. GeoVista uses the latitude, longitude, and triangle connectivity to build a mesh. VTK interpolates the values across those triangles, and the coastlines show where the wave patterns sit around Antarctica.

![A globe viewed from the south shows wave height around Antarctica, with red marking higher waves and blue marking lower waves.](/ecosystem/geovista-wave-height.webp)

*Rendered with GeoVista, PyVista, and VTK using the project’s WAVEWATCH III sample.*

The gallery example includes an interactive view, a Python script, and a notebook. Run it to rotate the globe or use the projected version to compare the same field on a flat map.

[Open the interactive globe and notebook](https://geovista.readthedocs.io/en/stable/generated/gallery/unstructured/tri.html) · [See the projected example](https://geovista.readthedocs.io/en/stable/generated/gallery/unstructured/tri_hammer.html)
