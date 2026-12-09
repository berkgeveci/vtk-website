#!/usr/bin/env python3
"""Render the eight-sided cylinder from Figure 4-1."""
from vtkmodules.vtkFiltersSources import vtkCylinderSource
from vtkmodules.vtkViewsScivis import vtkScivisView

# region cylinder
cylinder = vtkCylinderSource(resolution=8)
view = vtkScivisView(window_title="Cylinder", size=(800, 800),
                     background=(0.1, 0.2, 0.4), gradient_background=False)
view.show(cylinder, color="tomato", orientation=(30, -45, 0))
view.ResetCamera()
view.camera.Zoom(1.5)
view.Start()
# endregion cylinder
