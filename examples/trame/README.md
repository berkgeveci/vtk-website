# VTK and trame exhibits

Extract the ZIP and open a terminal in the extracted folder. For a single exhibit, run `uv run app.py` with Python 3.11 or later. For the full gallery, choose an exhibit by name.

```sh
uv run app.py turbine
```

Substitute `vessel`, `pulses`, `ct` or `shading` to open another exhibit. Open the local URL printed by trame. The applications use trame 4, trame-rca and VTK's scientific view preview from wheels.vtk.org. Each local server owns its scene, camera and selection. For the turbine's notebook, use `uv run --with jupyterlab jupyter lab blade-selection.ipynb`.

## Data

- The blade surface and nodal pressures come from the first stator of the [SU2 Aachen turbine case](https://github.com/su2code/TestCases/tree/master/turbomachinery/Aachen_turbine). Pressure is converted from Pa to kPa. The chart shows the axial position of each surface node relative to the minimum axial coordinate.
- The [blood-vessel mesh](https://github.com/pyvista/vtk-data/tree/master/Data/pvtu_blood_vessels) is the extracted, triangulated wall of the merged simulation grid. The error view samples unsigned distance from each original vertex to the simplified surface. Distances are in mesh units.
- The head scan is [FullHead from VTK Examples](https://gitlab.kitware.com/vtk/vtk-examples/-/blob/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/FullHead.mhd). The VTI retains the original direction matrix and spacing.
- The cow uses the BYU polygonal model distributed with the VTK User's Guide, chapter 5.
- The pulse exhibit uses an analytic velocity field. The two releases sample the same time-dependent field. The gray streamlines hold time fixed throughout integration.
