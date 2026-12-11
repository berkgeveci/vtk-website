# Data Formats

The [I/O format catalog](/features/io#format-catalog) lists readers, writers, and the modules or plugins that supply them. Search by format, filename extension, or implementation class.

For guidance on choosing a format, see [VTK Legacy, VTK XML, VTKHDF, and ADIOS2](/features/io#vtk-formats-and-adios2).

## Fides and ADIOS2

If your simulation already writes ADIOS2 variables, a Fides schema can describe which variables hold the mesh and which hold point or cell fields. VTK can then read the simulation’s BP output or consume its time steps over an SST stream. If you start with a VTK dataset, the Fides writer can save the data and its schema together. The [Fides file-format reference](https://docs.vtk.org/en/latest/vtk_file_formats/fides.html) shows both workflows in Python.
