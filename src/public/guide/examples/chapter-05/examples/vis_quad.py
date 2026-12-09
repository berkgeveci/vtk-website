#!/usr/bin/env python
"""Contour a sampled implicit function (Figure 5-2)."""
from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkViewsScivis import vtkScivisView

quadric = vtkQuadric(coefficients=(0.5, 1, 0.2, 0, 0.1, 0, 0, 0.2, 0, 0))
sample = vtkSampleFunction(sample_dimensions=(30, 30, 30), implicit_function=quadric)

# region contours
contours = vtkContourFilter(contour_values=[0.0, 0.3, 0.6, 0.9, 1.2])
view = vtkScivisView(window_title="Quadric contours", background="white",
                     gradient_background=False)
view.show(sample >> contours, color_array_name="scalars")
view.show(sample, representation="outline", color="black")
# endregion contours
view.Start()
